import 'dart:math';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'components.dart';
import 'design.dart';
import 'notebook.dart';
import 'preferences.dart';
import 'routes.dart';
import 'services/api.dart';
import 'services/audio.dart';
import 'voice_control.dart';

class Conversation extends StatefulWidget {
  const Conversation({
    super.key,
    required this.id,
    this.mode = 'live',
    this.quick = false,
  });
  final String id, mode;
  final bool quick;
  @override
  State<Conversation> createState() => _Conversation();
}

class _Conversation extends State<Conversation> {
  final field = TextEditingController();
  Json? session;
  Object? issue;
  bool starting = false, busy = false, recording = false, playing = false;
  int playback = 0;
  bool handsFree = false, showKeyboard = false;
  String source = 'keyboard';
  String? detectedLocale;
  late Notebook book;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    book = Notebook.of(context);
    if (!starting) {
      starting = true;
      load();
    }
  }

  @override
  void dispose() {
    playback++;
    stopPlayback();
    field.dispose();
    super.dispose();
  }

  Future<void> load() async {
    try {
      final data = widget.id == 'new'
          ? await book.api.post('/conversations', {
              'mode': widget.mode,
              'preferred_locale': book.preferences.output == 'auto'
                  ? book.preferences.ui
                  : book.preferences.output,
            })
          : await book.api.get('/conversations/${widget.id}') as Json;
      if (!mounted) return;
      if (widget.id == 'new') {
        context.replace(
          '${AppPaths.conversation(data['_id'])}${widget.quick ? '?entry=quick' : ''}',
        );
      } else {
        setState(() {
          session = data;
          issue = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => issue = e);
    }
  }

  void fail(Object e) {
    if (mounted) setState(() => issue = e);
  }

  Future<void> speak() async {
    final s = session;
    if (s == null || recording || !book.live) return;
    final epoch = ++playback;
    setState(() => playing = true);
    try {
      final bytes = await book.api.speech(s['reply'], s['reply_locale']);
      if (mounted && epoch == playback) await playAudio(bytes);
    } catch (e) {
      if (mounted && epoch == playback) {
        setState(() => handsFree = false);
        fail(e);
      }
    } finally {
      if (mounted && epoch == playback) setState(() => playing = false);
    }
  }

  void quiet() {
    playback++;
    stopPlayback();
    setState(() {
      playing = false;
      handsFree = false;
    });
  }

  Future<void> run(String path, Json body) async {
    if (busy || playing) return;
    setState(() {
      busy = true;
      issue = null;
    });
    try {
      final data = await book.api.post(
        '/conversations/${session!['_id']}/$path',
        body,
      );
      if (!mounted) return;
      setState(() {
        session = data;
        field.clear();
        source = 'keyboard';
      });
      if ((handsFree || book.preferences.aloud) &&
          book.live &&
          data['mode'] == 'live') {
        if (recording) setState(() => recording = false);
        await speak();
      }
    } catch (e) {
      if (mounted) {
        if (e is ApiError && e.status == 409) {
          await load();
        }
        if (mounted) setState(() => handsFree = false);
        fail(e);
      }
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> send([String? spoken]) async {
    final s = session!;
    final text = (spoken ?? field.text).trim();
    if (text.isEmpty) return;
    final token = List.generate(
      4,
      (_) => Random.secure().nextInt(1 << 30).toRadixString(16),
    ).join();
    await run('turns', {
      'text': text,
      'source': source,
      'input_locale':
          (source == 'microphone' ? detectedLocale : null) ??
          (book.preferences.input == 'auto'
              ? book.preferences.ui
              : book.preferences.input),
      if (source == 'microphone' && detectedLocale != null)
        'reply_locale': book.preferences.output == 'auto'
            ? detectedLocale
            : book.preferences.output,
      'client_turn_id': token,
      'revision': s['revision'],
      'proposal_id': s['pending_action']?['id'],
    });
  }

  String status(String state) => switch (state) {
    'awaiting_confirmation' => context.t.review,
    'needs_clarification' => context.t.clarify,
    'saved' => context.t.saved,
    'canceled' => context.t.cancelled,
    'committing' => context.t.thinking,
    _ => context.t.idle,
  };
  @override
  Widget build(BuildContext context) {
    final t = context.t, s = session;
    if (s == null) {
      return issue == null
          ? const LinearProgressIndicator()
          : Trouble(issue!, retry: load);
    }
    final sample = s['mode'] == 'sample',
        quick = widget.quick && s['revision'] == 0;
    final canSend = !busy && !playing && !recording && (book.live || sample);
    final showField = quick || sample || showKeyboard || issue != null;
    final motion = MediaQuery.disableAnimationsOf(context)
        ? Duration.zero
        : const Duration(milliseconds: 180);
    final pending = s['pending_action'];
    final samples =
        (book.capabilities['sample_turns'][s['preferred_locale']] as List)
            .cast<String>();
    final index = (s['revision'] as int).clamp(0, samples.length - 1);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Heading(
          quick
              ? t.quick
              : sample
              ? t.sampleMode
              : t.liveMode,
          sub: sample ? t.sampleHint : t.liveNotice,
        ),
        if (!book.live && !sample) ...[
          Sheet(
            color: AshaColors.pendingBg,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(t.keyHelp),
                TextButton(
                  onPressed: () => context.go(AppPaths.sampleConversation),
                  child: Text(t.sample),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
        ],
        Sheet(
          color: switch (s['state']) {
            'saved' => Theme.of(context).extension<NotebookStatus>()!.confirmed,
            'awaiting_confirmation' => Theme.of(
              context,
            ).extension<NotebookStatus>()!.pending,
            _ => AshaColors.cream,
          },
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  const Icon(Icons.graphic_eq, size: 22),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Semantics(
                      liveRegion: true,
                      child: Text(
                        playing
                            ? t.speaking
                            : busy
                            ? t.thinking
                            : recording
                            ? t.listening
                            : status(s['state']),
                        style: const TextStyle(fontWeight: FontWeight.w600),
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              AnimatedSize(
                duration: motion,
                alignment: Alignment.topLeft,
                child: SelectableText(
                  s['reply'],
                  style: const TextStyle(fontSize: 18, height: 1.55),
                ),
              ),
              if (book.live && !sample)
                TextButton.icon(
                  onPressed: playing
                      ? quiet
                      : recording || busy
                      ? null
                      : speak,
                  icon: Icon(playing ? Icons.stop : Icons.volume_up_outlined),
                  label: Text(playing ? t.stopAudio : t.replay),
                ),
              if (pending != null)
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    for (final action in ['confirm', 'cancel'])
                      OutlinedButton(
                        onPressed: canSend
                            ? () => run(action, {
                                'proposal_id': pending['id'],
                                'revision': s['revision'],
                              })
                            : null,
                        child: Text(action == 'confirm' ? t.approve : t.cancel),
                      ),
                  ],
                ),
              if (s['active_report_id'] != null)
                TextButton.icon(
                  onPressed: () =>
                      context.go(AppPaths.report(s['active_report_id'])),
                  icon: const Icon(Icons.menu_book_outlined),
                  label: Text(t.openReport),
                ),
            ],
          ),
        ),
        const SizedBox(height: 16),
        if (!sample)
          VoiceControl(
            enabled: book.live && !busy && !playing,
            autoSend: !quick,
            handsFree: handsFree,
            onHandsFree: (value) {
              if (mounted) setState(() => handsFree = value);
            },
            onError: fail,
            onActive: (v) {
              if (mounted) setState(() => recording = v);
            },
            onText: (text, locale) async {
              setState(() => detectedLocale = locale);
              field.text = text;
              source = 'microphone';
              if (!quick) {
                await send(text);
              }
            },
          ),
        if (sample)
          Sheet(
            color: AshaColors.white,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(samples[index]),
                const SizedBox(height: 8),
                OutlinedButton.icon(
                  onPressed: canSend
                      ? () {
                          source = 'sample';
                          send(samples[index]);
                        }
                      : null,
                  icon: const Icon(Icons.arrow_forward),
                  label: Text(t.sampleTurn),
                ),
              ],
            ),
          ),
        const SizedBox(height: 16),
        if (!showField)
          TextButton.icon(
            onPressed: busy || playing || recording
                ? null
                : () => setState(() => showKeyboard = true),
            icon: const Icon(Icons.keyboard_outlined),
            label: Text(t.typeInstead),
          ),
        if (showField)
          TextField(
            controller: field,
            minLines: 2,
            maxLines: 6,
            maxLength: 2000,
            enabled: !busy && !recording && !playing,
            decoration: InputDecoration(
              labelText: quick ? t.note : t.input,
              alignLabelWithHint: true,
            ),
          ),
        if (detectedLocale != null)
          Text(
            '${t.heardLanguage} · ${languages[detectedLocale]}',
            style: small,
          ),
        if (quick) Text(t.dictation, style: small),
        if (showField)
          Align(
            alignment: Alignment.centerRight,
            child: FilledButton.icon(
              onPressed: canSend ? () => send() : null,
              icon: const Icon(Icons.arrow_upward),
              label: Text(t.send),
            ),
          ),
        if (issue != null) ...[
          const SizedBox(height: 12),
          Trouble(issue!, retry: load),
        ],
        if ((s['turns'] as List).isNotEmpty)
          ExpansionTile(
            title: Text(t.history),
            children: [
              for (final turn in s['turns'])
                ListTile(
                  leading: Icon(
                    turn['role'] == 'worker'
                        ? Icons.person_outline
                        : Icons.graphic_eq,
                  ),
                  title: SelectableText(turn['text']),
                ),
            ],
          ),
      ],
    );
  }
}
