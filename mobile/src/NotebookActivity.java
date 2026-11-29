package org.ashasathi.mobile;

import android.Manifest;
import android.app.*;
import android.os.Bundle;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import java.net.InetAddress;
import java.net.HttpURLConnection;
import java.net.URL;

public class NotebookActivity extends Activity {
    private WebView web;
    private LocalConnection link;
    private PermissionRequest waiting;
    private String origin;
    private int generation;

    public void onCreate(Bundle state) { super.onCreate(state); setup(); }
    private void setup() {
        shutdown();
        LinearLayout form = new LinearLayout(this);
        form.setOrientation(LinearLayout.VERTICAL);
        int pad=(int)(24*getResources().getDisplayMetrics().density);
        form.setPadding(pad,pad*2,pad,pad);
        form.setBackgroundColor(Color.rgb(250,247,242));
        TextView title=new TextView(this); title.setText("AshaSathi"); title.setTextSize(36);
        TextView hint=new TextView(this); hint.setText("Connect to your computer on the same trusted Wi-Fi. Enter its IPv4 address. Keep Docker running on port 3000. Use fictional visits only.");
        hint.setTextSize(17);
        EditText ip=new EditText(this); ip.setSingleLine(true); ip.setHint("Computer IPv4 address");
        ip.setText(getPreferences(0).getString("host",""));
        Button start=new Button(this);start.setText("Open notebook");
        TextView status=new TextView(this);
        form.addView(title);form.addView(hint);form.addView(ip);form.addView(start);form.addView(status);
        setContentView(form);
        start.setOnClickListener(v->{
            String host=ip.getText().toString().trim();
            if (!host.matches("[0-9]{1,3}(\\.[0-9]{1,3}){3}")) { ip.setError("Enter an IPv4 address");return; }
            start.setEnabled(false);status.setText("Checking the notebook…");
            final int attempt=++generation;
            new Thread(()->{
                try {
                    InetAddress target=InetAddress.getByName(host);
                    if (!target.isSiteLocalAddress()) throw new Exception();
                    HttpURLConnection health=(HttpURLConnection)new URL("http://"+host+":3000/api/v1/ready").openConnection();
                    try { health.setConnectTimeout(5000);health.setReadTimeout(5000);health.setInstanceFollowRedirects(false);
                        if(health.getResponseCode()!=200)throw new Exception();
                    } finally { health.disconnect(); }
                    LocalConnection connection=new LocalConnection(target,getPreferences(0).getInt("port",0));
                    runOnUiThread(()->{
                        if(attempt!=generation||isFinishing()){connection.close();return;}
                        if(!host.equals(getPreferences(0).getString("host",""))) CookieManager.getInstance().removeAllCookies(null);
                        link=connection; getPreferences(0).edit().putString("host",host).putInt("port",link.server.getLocalPort()).apply();
                        showNotebook();
                    });
                } catch(Exception failure){runOnUiThread(()->{start.setEnabled(true);status.setText("Could not reach AshaSathi. Check the IP, Wi-Fi, Docker and the computer’s port 3000 firewall rule.");});}
            }).start();
        });
    }
    private void showNotebook(){
        origin="http://127.0.0.1:"+link.server.getLocalPort();
        web=new WebView(this);web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);web.getSettings().setAllowFileAccess(false);
        web.getSettings().setAllowContentAccess(false);web.getSettings().setMediaPlaybackRequiresUserGesture(false);
        web.setWebViewClient(new WebViewClient(){
            public void onPageFinished(WebView view,String url){
                if(!url.startsWith(origin+"/"))return;

                verifyFrame(view,0);
            }
            public void onReceivedError(WebView view,WebResourceRequest request,WebResourceError error){
                if(request.isForMainFrame())Toast.makeText(NotebookActivity.this,"Connection lost. Press Back to reconnect.",Toast.LENGTH_LONG).show();
            }
            public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest req){
                return !req.getUrl().toString().startsWith(origin+"/");
            }
        });
        web.setWebChromeClient(new WebChromeClient(){
            public void onPermissionRequest(PermissionRequest req){
                if(!req.getOrigin().toString().equals(origin+"/")&&!req.getOrigin().toString().equals(origin)){req.deny();return;}
                if(!java.util.Arrays.asList(req.getResources()).contains(PermissionRequest.RESOURCE_AUDIO_CAPTURE)){req.deny();return;}
                if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)==PackageManager.PERMISSION_GRANTED)grantMic(req);
                else {waiting=req;requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO},7);}
            }
            public void onPermissionRequestCanceled(PermissionRequest req){if(waiting==req)waiting=null;}
        });
        setContentView(web);web.loadUrl(origin+"/home");
    }
    private void verifyFrame(WebView view,int attempt){
        if(view!=web)return;
        view.evaluateJavascript("!!document.querySelector('flutter-view') && !document.getElementById('boot') && window.isSecureContext",result->{
            if("true".equals(result))android.util.Log.i("AshaSathi","Notebook rendered in a secure WebView origin");
            else if(attempt<20)view.postDelayed(()->verifyFrame(view,attempt+1),1000);
        });
    }
    private void grantMic(PermissionRequest req){req.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});}
    public void onRequestPermissionsResult(int code,String[] permissions,int[] grants){
        super.onRequestPermissionsResult(code,permissions,grants);
        if(code==7 && waiting!=null){if(grants.length>0&&grants[0]==PackageManager.PERMISSION_GRANTED)grantMic(waiting);else waiting.deny();waiting=null;}
    }
    public void onBackPressed(){if(web!=null&&web.canGoBack())web.goBack();else if(web!=null)setup();else super.onBackPressed();}
    protected void onStop(){if(web!=null){web.evaluateJavascript("window.ashaVoice?.closeCapture();window.ashaVoice?.silence()",null);web.onPause();}super.onStop();}
    protected void onResume(){super.onResume();if(web!=null)web.onResume();}
    private void shutdown(){generation++;if(waiting!=null){waiting.deny();waiting=null;}if(web!=null){web.destroy();web=null;}if(link!=null){link.close();link=null;}}
    protected void onDestroy(){shutdown();super.onDestroy();}
}
