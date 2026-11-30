import 'dart:js_interop';
import 'dart:typed_data';

@JS('ashaVoice.start')
external JSPromise<JSAny?> _start();
@JS('ashaVoice.stop')
external JSUint8Array _stop();
@JS('ashaVoice.closeCapture')
external void closeMicrophone();
@JS('ashaVoice.level')
external double microphoneLevel();
@JS('ashaVoice.play')
external JSPromise<JSAny?> _play(JSUint8Array data);
@JS('ashaVoice.silence')
external void stopPlayback();
@JS('ashaVoice.prime')
external void primePlayback();

Future<void> startMicrophone() async => await _start().toDart;
Uint8List finishMicrophone() => _stop().toDart;
Future<void> playAudio(Uint8List data) async => await _play(data.toJS).toDart;
