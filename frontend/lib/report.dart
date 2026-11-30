import 'package:flutter/material.dart';
import 'package:web/web.dart' as web;
import 'components.dart';
import 'design.dart';
import 'notebook.dart';
import 'services/api.dart';
import 'services/audio.dart';
import 'settings.dart';

class Report extends StatefulWidget {
  const Report({super.key, required this.id});
  final String id;
  @override
  State<Report> createState() => _Report();
}

class _Report extends State<Report> {
  Json? row;
  Object? issue;
  String locale = 'en-IN', text = '';
  bool busy = false, playing = false;
  int epoch = 0, loadEpoch = 0;
  int? generation;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final current = Notebook.of(context).generation;
    if (!TickerMode.valuesOf(context).enabled && playing) {
      epoch++;
      stopPlayback();
      playing = false;
    }
    if (generation != current) {
      generation = current;
      epoch++;
      row = null;
      issue = null;
      text = '';
      load();
    }
  }

  @override
  void dispose() {
    epoch++;
    stopPlayback();
    super.dispose();
  }

  Future<void> load() async {
    final current = ++loadEpoch;
    try {
      final r =
          await Notebook.of(context).api.get('/reports/${widget.id}') as Json;
      if (mounted && current == loadEpoch) {
        setState(() => row = r);
        await translate(locale);
      }
    } catch (e) {
      if (mounted && current == loadEpoch) setState(() => issue = e);
    }
  }

  Future<void> translate(String language) async {
    final current = ++epoch;
    stopPlayback();
    setState(() {
      busy = true;
      playing = false;
      issue = null;
      text = '';
      locale = language;
    });
    try {
      final view = await Notebook.of(
        context,
      ).api.post('/reports/${widget.id}/translate', {'locale': language});
      if (mounted && current == epoch) setState(() => text = view['text']);
    } catch (e) {
      if (mounted && current == epoch) setState(() => issue = e);
    } finally {
      if (mounted && current == epoch) setState(() => busy = false);
    }
  }

  Future<void> speak() async {
    final current = ++epoch;
    if (playing) {
      stopPlayback();
      setState(() => playing = false);
      return;
    }
    setState(() => playing = true);
    try {
      final bytes = await Notebook.of(context).api.speech(text, locale);
      if (mounted && current == epoch) await playAudio(bytes);
    } catch (e) {
      if (mounted && current == epoch) setState(() => issue = e);
    } finally {
      if (mounted && current == epoch) setState(() => playing = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = context.t, r = row;
    if (r == null) {
      return issue == null
          ? const LinearProgressIndicator()
          : Trouble(issue!, retry: load);
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Heading(t.report, sub: t.fiction),
        Sheet(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(r['household_name'], style: title(30)),
              Text(
                [
                  r['area'],
                  visitWhen(r),
                ].where((value) => value != '').join(' · '),
                style: small,
              ),
              SelectableText(r['_id'], style: mono),
              const Divider(height: 32),
              Text(t.english, style: title(22)),
              for (final o in r['observations'])
                Padding(
                  padding: const EdgeInsets.only(top: 8),
                  child: SelectableText(o['text_en']),
                ),
              if (r['health_centre_visited'] != null)
                Text(
                  r['health_centre_visited']
                      ? 'Health centre visited.'
                      : 'Health centre not visited.',
                ),
              if (r['followup'] != null) ...[
                const SizedBox(height: 16),
                Text(t.next, style: title(20)),
                Text(r['followup']['reason_en']),
                Text(
                  '${ist(r['followup']['due_at_utc'])} IST · ${r['followup']['status']}',
                ),
              ],
              const SizedBox(height: 16),
              Text(
                '${t.saved} · ${r['mode'] == 'sample' ? t.sampleMode : t.liveMode}',
                style: small,
              ),
            ],
          ),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            OutlinedButton.icon(
              onPressed: () => web.window.open(
                '/api/v1/reports/${widget.id}/export/print',
                '_blank',
                'noopener',
              ),
              icon: const Icon(Icons.picture_as_pdf_outlined),
              label: Text(t.exportPdf),
            ),
            OutlinedButton.icon(
              onPressed: () =>
                  (web.HTMLAnchorElement()
                        ..href = '/api/v1/reports/${widget.id}/export/csv'
                        ..download = 'ashasathi-visit.csv')
                      .click(),
              icon: const Icon(Icons.table_chart_outlined),
              label: Text(t.exportSheet),
            ),
          ],
        ),
        const SizedBox(height: 24),
        LanguageField(t.choose, locale, translate),
        if (busy) const LinearProgressIndicator(),
        if (locale != 'en-IN' && text.isNotEmpty)
          Sheet(
            color: AshaColors.cream,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(t.translated, style: title(22)),
                const SizedBox(height: 12),
                SelectableText(text),
              ],
            ),
          ),
        if (Notebook.of(context).voice && text.isNotEmpty)
          TextButton.icon(
            onPressed: speak,
            icon: Icon(playing ? Icons.stop : Icons.volume_up_outlined),
            label: Text(playing ? t.stopAudio : t.replay),
          ),
        if (issue != null) Trouble(issue!, retry: () => translate(locale)),
      ],
    );
  }
}
