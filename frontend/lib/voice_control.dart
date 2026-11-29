import 'dart:async';
import 'package:flutter/material.dart';
import 'design.dart';
import 'notebook.dart';
import 'services/audio.dart';

class VoiceControl extends StatefulWidget {
  const VoiceControl({
    super.key,
    required this.enabled,
    required this.onText,
    required this.onError,
    required this.onActive,
  });
  final bool enabled;
  final Future<void> Function(String) onText;
  final void Function(Object) onError;
  final ValueChanged<bool> onActive;
  @override
  State<VoiceControl> createState() => _VoiceControl();
}

class _VoiceControl extends State<VoiceControl> {
  String phase = 'idle';
  Timer? timer;
  @override
  void dispose() {
    timer?.cancel();
    closeMicrophone();
    super.dispose();
  }

  Future<void> toggle() async {
    if (phase == 'transcribing' || phase == 'starting') return;
    final book = Notebook.of(context), t = context.t;
    if (phase == 'listening') {
      timer?.cancel();
      setState(() => phase = 'transcribing');
      try {
        final audio = finishMicrophone();
        final text = await book.api.transcribe(audio, book.preferences.input);
        if (mounted) await widget.onText(text);
      } catch (e) {
        if (mounted) widget.onError(e);
      } finally {
        if (mounted) {
          setState(() => phase = 'idle');
          widget.onActive(false);
        }
      }
      return;
    }
    setState(() => phase = 'starting');
    widget.onActive(true);
    try {
      await startMicrophone();
      if (!mounted) return;
      setState(() => phase = 'listening');
      timer = Timer(const Duration(seconds: 28), toggle);
    } catch (e) {
      if (mounted) {
        setState(() => phase = 'idle');
        widget.onActive(false);
        widget.onError(t.micError);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = context.t;
    final label = switch (phase) {
      'listening' => t.stop,
      'transcribing' => t.transcribing,
      'starting' => t.mic,
      _ => t.mic,
    };
    return Semantics(
      liveRegion: true,
      child: FilledButton.icon(
        style: FilledButton.styleFrom(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 16),
          backgroundColor: phase == 'listening'
              ? AshaColors.overdue
              : AshaColors.ink,
        ),
        onPressed: phase == 'listening' || (widget.enabled && phase == 'idle')
            ? toggle
            : null,
        icon: Icon(
          phase == 'listening'
              ? Icons.stop_circle_outlined
              : Icons.mic_none_rounded,
        ),
        label: Text(label),
      ),
    );
  }
}
