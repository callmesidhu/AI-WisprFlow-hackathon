import 'package:flutter/foundation.dart';
import 'package:web/web.dart' as web;

const languages = {'en-IN': 'English', 'ml-IN': 'മലയാളം', 'hi-IN': 'हिन्दी'};

class Preferences extends ChangeNotifier {
  String _read(String key) {
    final value = web.window.localStorage.getItem('asha.$key');
    return languages.containsKey(value) ? value! : 'en-IN';
  }

  String get ui => _read('ui');
  String get input => _read('input');
  String get output => _read('output');
  bool get aloud => web.window.localStorage.getItem('asha.aloud') == 'true';
  void set(String key, String value) {
    web.window.localStorage.setItem('asha.$key', value);
    notifyListeners();
  }
}
