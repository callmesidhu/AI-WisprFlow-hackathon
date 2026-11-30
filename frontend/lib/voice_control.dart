import 'dart:async';
import 'package:flutter/material.dart';
import 'design.dart';
import 'notebook.dart';
import 'services/audio.dart';

class VoiceControl extends StatefulWidget {
  const VoiceControl({
    super.key,
    required this.enabled,
    required this.handsFree,
    required this.autoSend,
    required this.onHandsFree,
    required this.onText,
    required this.onError,
    required this.onActive,
    required this.onPhase,
  });
  final bool enabled, handsFree, autoSend;
  final ValueChanged<bool> onHandsFree;
  final Future<void> Function(String text, String locale) onText;
  final void Function(Object) onError;
  final ValueChanged<bool> onActive;
  final ValueChanged<String> onPhase;
  @override
  State<VoiceControl> createState() => VoiceControlState();
}

class VoiceControlState extends State<VoiceControl> {
  String phase = 'idle';
  Timer? timer, meter;
  double level = 0;
  int voiced = 0, quietTicks = 0, ticks = 0, generation = 0;

  void pause() {
    widget.onHandsFree(false);
    if (phase == 'starting' || phase == 'listening') {
      generation++;
      timer?.cancel();
      meter?.cancel();
      closeMicrophone();
      setState(() => phase = 'idle');
      widget.onPhase('idle');
      widget.onActive(false);
    }
  }

  void monitor(Timer _) {
    final signal = microphoneLevel();
    if (signal == -2) {
      pause();
      return;
    }
    setState(() => level = signal.clamp(0.0, 1.0));
    if (!widget.handsFree || signal < 0) return;
    ticks++;
    if (signal >= 0.012) {
      voiced++;
      quietTicks = 0;
    } else {
      quietTicks++;
    }
    if (voiced >= 2 && quietTicks >= 16) {
      toggle();
    } else if (voiced < 2 && ticks >= 110) {
      pause();
      widget.onError(context.t.noVoice);
    }
  }

  @override
  void dispose() {
    timer?.cancel();
    meter?.cancel();
    closeMicrophone();
    super.dispose();
  }

  Future<void> toggle() async {
    if (phase == 'transcribing' || phase == 'starting') return;
    final book = Notebook.of(context), t = context.t;
    if (phase == 'listening') {
      timer?.cancel();
      meter?.cancel();
      setState(() => phase = 'transcribing');
      widget.onPhase('transcribing');
      try {
        final audio = finishMicrophone();
        final transcript = await book.api.transcribe(
          audio,
          book.preferences.input,
        );
        if (mounted) await widget.onText(transcript.text, transcript.locale);
      } catch (e) {
        if (mounted) {
          widget.onHandsFree(false);
          widget.onError(e);
        }
      } finally {
        if (mounted) {
          setState(() => phase = 'idle');
          widget.onPhase('idle');
          widget.onActive(false);
          WidgetsBinding.instance.addPostFrameCallback((_) {
            if (mounted &&
                widget.enabled &&
                widget.handsFree &&
                phase == 'idle') {
              toggle();
            }
          });
        }
      }
      return;
    }
    final attempt = ++generation;
    if (book.preferences.aloud) primePlayback();
    setState(() => phase = 'starting');
    widget.onPhase('starting');
    widget.onActive(true);
    try {
      await startMicrophone();
      if (!mounted || attempt != generation) return;
      setState(() {
        phase = 'listening';
        level = 0;
        voiced = quietTicks = ticks = 0;
      });
      meter = Timer.periodic(const Duration(milliseconds: 100), monitor);
      widget.onPhase('listening');
      timer = Timer(const Duration(seconds: 28), toggle);
    } catch (e) {
      if (mounted && attempt == generation) {
        widget.onHandsFree(false);
        setState(() => phase = 'idle');
        widget.onPhase('idle');
        widget.onActive(false);
        widget.onError(t.micError);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = context.t;
    final listening = phase == 'listening';
    final label = switch (phase) {
      'listening' => widget.handsFree ? t.sendNow : t.stop,
      'transcribing' => t.transcribing,
      'starting' => t.openingMic,
      _ => t.mic,
    };
    final motion = MediaQuery.disableAnimationsOf(context)
        ? Duration.zero
        : const Duration(milliseconds: 180);
    return Semantics(
      liveRegion: true,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (listening && widget.handsFree) ...[
            Text(t.autoHint, style: small),
            const SizedBox(height: 8),
          ],
          Wrap(
            spacing: 10,
            runSpacing: 8,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              FilledButton.icon(
                onPressed: listening
                    ? toggle
                    : widget.enabled && phase == 'idle'
                    ? () {
                        widget.onHandsFree(widget.autoSend);
                        toggle();
                      }
                    : null,
                icon: AnimatedSwitcher(
                  duration: motion,
                  child: Icon(
                    listening ? Icons.arrow_upward : Icons.mic_none,
                    key: ValueKey(listening),
                  ),
                ),
                label: Text(label),
              ),
              if (widget.handsFree)
                OutlinedButton.icon(
                  onPressed: pause,
                  icon: const Icon(Icons.pause),
                  label: Text(t.pauseVoice),
                ),
              if (listening)
                ExcludeSemantics(
                  child: SizedBox(
                    width: 46,
                    height: 24,
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                      children: [
                        for (final scale in [.5, .8, 1.0, .8, .5])
                          AnimatedContainer(
                            duration: motion,
                            width: 4,
                            height: 4 + (level * 180).clamp(0, 20) * scale,
                            decoration: BoxDecoration(
                              color: AshaColors.confirmed,
                              borderRadius: BorderRadius.circular(3),
                            ),
                          ),
                      ],
                    ),
                  ),
                ),
            ],
          ),
        ],
      ),
    );
  }
}
