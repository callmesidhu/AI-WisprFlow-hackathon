import 'package:flutter/widgets.dart';
import 'services/api.dart';
import 'preferences.dart';

class Notebook extends InheritedWidget {
  const Notebook({
    super.key,
    required this.api,
    required this.preferences,
    required this.capabilities,
    required this.onReset,
    required this.generation,
    required super.child,
  });
  final Api api;
  final Preferences preferences;
  final Json capabilities;
  final VoidCallback onReset;
  final int generation;
  static Notebook of(BuildContext context) =>
      context.dependOnInheritedWidgetOfExactType<Notebook>()!;
  bool get live => capabilities['live'] == true;
  bool get voice =>
      (capabilities['languages'] as List?)?.any(
        (lang) => lang['stt'] == 'configured' && lang['tts'] == 'configured',
      ) ??
      false;
  @override
  bool updateShouldNotify(Notebook old) =>
      old.capabilities != capabilities ||
      old.preferences != preferences ||
      old.generation != generation;
}
