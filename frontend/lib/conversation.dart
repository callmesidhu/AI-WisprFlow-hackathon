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
import 'conversation_messages.dart';

class Conversation extends StatefulWidget {
  const Conversation({
    super.key,
    required this.id,
    this.mode = 'live',
    this.quick = false,
    this.suggestedVisit = false,
  });
  final String id, mode;
  final bool quick, suggestedVisit;
  @override
  State<Conversation> createState() => _Conversation();
}

class _Conversation extends State<Conversation> {
  final field = TextEditingController();
  Json? session;
  Object? issue;
  VoidCallback? retry;
  final latestTurn = GlobalKey();
  final voice = GlobalKey<VoiceControlState>();
  String micPhase = 'idle';
  bool preparingAudio = false;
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
        final query = <String, String>{
          if (widget.quick) 'entry': 'quick',
          if (widget.suggestedVisit) 'suggestion': 'visit',
        };
        context.replace(
          Uri(
            path: AppPaths.conversation(data['_id']),
            queryParameters: query.isEmpty ? null : query,
          ).toString(),
        );
      } else {
        setState(() {
          session = data;
          issue = null;
          if (widget.suggestedVisit &&
              data['revision'] == 0 &&
              field.text.isEmpty) {
            final samples =
                book.capabilities['sample_turns'][data['preferred_locale']]
                    as List;
            field.text = samples.first as String;
            showKeyboard = true;
          }
        });
      }
    } catch (e) {
      if (mounted) setState(() => issue = e);
    }
  }

  void fail(Object error, {VoidCallback? retryAction}) {
    if (!mounted) return;
    setState(() {
      issue = error;
      retry = retryAction;
    });
  }

  void revealLatest() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final turn = latestTurn.currentContext;
      if (!mounted || turn == null) return;
      Scrollable.ensureVisible(
        turn,
        alignment: .08,
        duration: MediaQuery.disableAnimationsOf(context)
            ? Duration.zero
            : const Duration(milliseconds: 240),
        curve: Curves.easeOut,
      );
    });
  }

  Future<void> speak() async {
    final s = session;
    if (s == null || recording || !book.voice) return;
    final epoch = ++playback;
    setState(() {
      playing = true;
      preparingAudio = true;
      issue = null;
    });
    try {
      final bytes = await book.api.speech(s['reply'], s['reply_locale']);
      if (mounted && epoch == playback) {
        setState(() => preparingAudio = false);
        await playAudio(bytes);
      }
    } catch (e) {
      if (mounted && epoch == playback) {
        setState(() => handsFree = false);
        fail(e, retryAction: speak);
      }
    } finally {
      if (mounted && epoch == playback) {
        setState(() {
          playing = false;
          preparingAudio = false;
        });
      }
    }
  }

  void quiet({bool pauseConversation = true}) {
    playback++;
    stopPlayback();
    setState(() {
      playing = false;
      preparingAudio = false;
      if (pauseConversation) handsFree = false;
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
      revealLatest();
      if (book.preferences.aloud && book.voice && data['mode'] == 'live') {
        if (recording) setState(() => recording = false);
        await speak();
      }
    } catch (e) {
      if (mounted) {
        if (e is ApiError && e.status == 409) {
          await load();
        }
        if (mounted) setState(() => handsFree = false);
        final canRetry = e is! ApiError || e.status >= 500 || e.status == 429;
        fail(e, retryAction: canRetry ? () => run(path, body) : null);
      }
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> send([String? spoken]) async {
    final s = session!;
    final text = (spoken ?? field.text).trim();
    if (text.isEmpty) return;
    if (book.voice && book.preferences.aloud) primePlayback();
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
    final canInterrupt = !busy && !playing && micPhase != 'transcribing';
    final showField = quick || sample || showKeyboard || issue != null;
    final motion = MediaQuery.disableAnimationsOf(context)
        ? Duration.zero
        : const Duration(milliseconds: 180);
    final pending = s['pending_action'];
    final turns = (s['turns'] as List).cast<Json>();
    final previousTurns = turns.isEmpty
        ? <Json>[]
        : turns.sublist(0, turns.length - 1);
    final reviewFields = (s['review_fields'] as List? ?? const []).cast<Json>();
    final showReview = pending != null && reviewFields.isNotEmpty;
    final activity = playing
        ? (preparingAudio ? t.preparingAudio : t.speaking)
        : busy
        ? t.thinking
        : switch (micPhase) {
            'starting' => t.openingMic,
            'listening' => t.listening,
            'transcribing' => t.transcribing,
            _ =>
              showKeyboard && s['state'] == 'ready'
                  ? t.typePrompt
                  : status(s['state']),
          };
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
        if (book.voice && !sample) ...[
          FilterChip(
            label: Text(book.preferences.aloud ? t.soundOn : t.soundOff),
            avatar: Icon(
              book.preferences.aloud ? Icons.volume_up : Icons.volume_off,
            ),
            selected: book.preferences.aloud,
            showCheckmark: false,
            onSelected: (enabled) {
              book.preferences.set('aloud', enabled.toString());
              if (enabled) {
                primePlayback();
              } else if (playing) {
                quiet(pauseConversation: false);
              }
              setState(() {});
            },
          ),
          const SizedBox(height: 12),
        ],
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
        if (previousTurns.length > 4)
          ExpansionTile(
            title: Text(t.history),
            children: [
              for (final turn in previousTurns.take(previousTurns.length - 4))
                ConversationMessage(turn: turn),
            ],
          ),
        for (final turn in previousTurns.skip(
          previousTurns.length > 4 ? previousTurns.length - 4 : 0,
        ))
          ConversationMessage(turn: turn),
        Sheet(
          key: latestTurn,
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
                        activity,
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
                  showReview ? (s['review_prompt'] ?? s['reply']) : s['reply'],
                  style: const TextStyle(fontSize: 18, height: 1.55),
                ),
              ),
              if (showReview) ...[
                const SizedBox(height: 12),
                ReviewDetails(fields: reviewFields),
                const SizedBox(height: 8),
                if (!sample) Text(t.correctionHint, style: small),
              ],
              if (book.voice && !sample)
                TextButton.icon(
                  onPressed: playing
                      ? quiet
                      : recording || busy
                      ? null
                      : () {
                          primePlayback();
                          speak();
                        },
                  icon: Icon(playing ? Icons.stop : Icons.volume_up_outlined),
                  label: Text(playing ? t.stopAudio : t.replay),
                ),
              if (pending != null)
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    FilledButton.icon(
                      onPressed: canInterrupt
                          ? () {
                              voice.currentState?.pause();
                              run('confirm', {
                                'proposal_id': pending['id'],
                                'revision': s['revision'],
                              });
                            }
                          : null,
                      icon: const Icon(Icons.check),
                      label: Text(t.approve),
                    ),
                    TextButton(
                      onPressed: canInterrupt
                          ? () {
                              voice.currentState?.pause();
                              run('cancel', {
                                'proposal_id': pending['id'],
                                'revision': s['revision'],
                              });
                            }
                          : null,
                      child: Text(t.cancel),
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
        if (!sample && book.voice)
          VoiceControl(
            key: voice,
            enabled: book.live && !busy && !playing,
            autoSend: !quick,
            handsFree: handsFree,
            onHandsFree: (value) {
              if (mounted) setState(() => handsFree = value);
            },
            onError: fail,
            onPhase: (phase) {
              if (mounted) {
                setState(() {
                  micPhase = phase;
                  if (phase == 'starting') issue = null;
                });
              }
            },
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
        if (!sample && !quick && s['revision'] == 0 && book.live) ...[
          const SizedBox(height: 12),
          Text(t.suggestionLabel, style: small),
          Wrap(
            spacing: 8,
            runSpacing: 4,
            children: [
              for (final prompt in [
                (label: t.suggestVisit, text: samples.first),
                (label: t.suggestReminder, text: samples.last),
              ])
                OutlinedButton(
                  onPressed: canInterrupt
                      ? () {
                          voice.currentState?.pause();
                          setState(() {
                            field.text = prompt.text;
                            field.selection = TextSelection.collapsed(
                              offset: field.text.length,
                            );
                            source = 'keyboard';
                            showKeyboard = true;
                          });
                        }
                      : null,
                  child: Text(prompt.label),
                ),
            ],
          ),
        ],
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
            onPressed: !canInterrupt
                ? null
                : () {
                    voice.currentState?.pause();
                    setState(() => showKeyboard = true);
                  },
            icon: const Icon(Icons.keyboard_outlined),
            label: Text(t.typeInstead),
          ),
        if (showField)
          TextField(
            controller: field,
            minLines: 2,
            maxLines: 6,
            maxLength: 2000,
            autofocus: showKeyboard && !quick && !sample,
            onChanged: (_) {
              if (retry != null) setState(() => retry = null);
            },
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
          ValueListenableBuilder<TextEditingValue>(
            valueListenable: field,
            builder: (context, value, child) => Align(
              alignment: Alignment.centerRight,
              child: FilledButton.icon(
                onPressed: canSend && value.text.trim().isNotEmpty
                    ? () => send()
                    : null,
                icon: const Icon(Icons.arrow_upward),
                label: Text(t.send),
              ),
            ),
          ),
        if (issue != null) ...[
          const SizedBox(height: 12),
          Trouble(issue!, retry: busy || playing || recording ? null : retry),
          if (!sample &&
              issue is ApiError &&
              [429, 503].contains((issue as ApiError).status))
            TextButton(
              onPressed: () => context.go(AppPaths.sampleConversation),
              child: Text(t.sample),
            ),
        ],
      ],
    );
  }
}
