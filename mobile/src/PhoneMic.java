package org.ashasathi.mobile;

import android.media.*;
import android.util.Base64;
import android.webkit.JavascriptInterface;
import java.io.ByteArrayOutputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;

/** Mono 16 kHz PCM for Android WebViews whose Web Audio capture is unavailable. */
final class PhoneMic {
    private final NotebookActivity activity;
    private AudioRecord recorder;
    private Thread reader;
    private final ByteArrayOutputStream pcm=new ByteArrayOutputStream();
    private volatile boolean active;
    private volatile double rms;
    @JavascriptInterface public double level(){return active?rms:0;}

    PhoneMic(NotebookActivity activity){this.activity=activity;}
    @JavascriptInterface public void request(){activity.runOnUiThread(activity::requestPhoneMic);}
    synchronized boolean begin(){
        close();
        pcm.reset();
        try{
            int min=AudioRecord.getMinBufferSize(16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT);
            if(min<=0)return false;
            recorder=new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION,16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT,Math.max(min,6400));
            recorder.startRecording();
            if(recorder.getRecordingState()!=AudioRecord.RECORDSTATE_RECORDING){close();return false;}
            final AudioRecord source=recorder;
            active=true;
            rms=0;
            reader=new Thread(()->{
                byte[] chunk=new byte[3200];
                while(active && pcm.size()<928000){
                    int count=source.read(chunk,0,chunk.length);
                    if(count<=0)break;
                    double sum=0;
                    for(int i=0;i+1<count;i+=2){
                        int sample=(chunk[i+1]<<8)|(chunk[i]&255);
                        sum+=(double)sample*sample;
                    }
                    rms=Math.sqrt(sum/Math.max(1,count/2))/32768;
                    pcm.write(chunk,0,count);
                }
                try {source.stop();} catch(IllegalStateException ignored){}
            },"notebook-microphone");
            reader.start();return true;
        }catch(RuntimeException failed){close();return false;}
    }
    @JavascriptInterface public synchronized String finish(){
        close();
        byte[] data=pcm.toByteArray();pcm.reset();
        ByteBuffer wav=ByteBuffer.allocate(44+data.length).order(ByteOrder.LITTLE_ENDIAN);
        wav.putInt(0x46464952).putInt(36+data.length).putInt(0x45564157).putInt(0x20746d66).putInt(16)
           .putShort((short)1).putShort((short)1).putInt(16000).putInt(32000).putShort((short)2)
           .putShort((short)16).putInt(0x61746164).putInt(data.length).put(data);
        return Base64.encodeToString(wav.array(),Base64.NO_WRAP);
    }
    @JavascriptInterface public synchronized void abort(){close();pcm.reset();}
    private void close(){
        active=false;
        if(recorder!=null){
            try{recorder.stop();}catch(IllegalStateException ignored){}
            if(reader!=null)try{reader.join(1000);}catch(InterruptedException e){Thread.currentThread().interrupt();}
            recorder.release();recorder=null;reader=null;
        }
    }
}
