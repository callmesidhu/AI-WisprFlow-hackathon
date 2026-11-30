import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'components.dart';
import 'design.dart';
import 'notebook.dart';
import 'preferences.dart';
import 'routes.dart';

class LanguageField extends StatelessWidget {
  const LanguageField(
    this.label,
    this.value,
    this.change, {
    super.key,
    this.automatic,
  });
  final String label, value;
  final String? automatic;
  final ValueChanged<String> change;
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 16),
    child: DropdownButtonFormField<String>(
      key: ValueKey('$label$value'),
      initialValue: value,
      isExpanded: true,
      decoration: InputDecoration(labelText: label),
      items: [
        if (automatic != null)
          DropdownMenuItem(value: 'auto', child: Text(automatic!)),
        for (final e in languages.entries)
          DropdownMenuItem(value: e.key, child: Text(e.value)),
      ],
      onChanged: (v) {
        if (v != null) change(v);
      },
    ),
  );
}

class Settings extends StatelessWidget {
  const Settings({super.key});
  @override
  Widget build(BuildContext context) {
    final t = context.t, book = Notebook.of(context), p = book.preferences;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Heading(t.settings),
        Sheet(
          child: ListenableBuilder(
            listenable: p,
            builder: (context, _) => Column(
              children: [
                LanguageField(t.uiLang, p.ui, (v) => p.set('ui', v)),
                LanguageField(
                  t.inLang,
                  p.input,
                  (v) => p.set('voice.input', v),
                  automatic: t.detectLanguage,
                ),
                LanguageField(
                  t.outLang,
                  p.output,
                  (v) => p.set('voice.output', v),
                  automatic: t.matchLanguage,
                ),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: Text(t.speaker),
                  value: p.aloud,
                  onChanged: (v) => p.set('aloud', v.toString()),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Sheet(
          color: AshaColors.cream,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(book.voice ? t.ready : t.unavailable, style: title(22)),
              const SizedBox(height: 8),
              Text(
                book.live
                    ? (book.capabilities['llm_provider'] == 'Gemini'
                          ? 'Gemini (${book.capabilities['llm_model'] ?? 'gemini'}) · Sarvam AI (STT/TTS/Translate)'
                          : 'Sarvam AI · Saaras v4 / Bulbul v3 / Sarvam-105B / Sarvam Translate')
                    : t.keyHelp,
              ),
              const SizedBox(height: 12),
              Text(t.liveNotice),
              const SizedBox(height: 12),
              Text(t.permission),
            ],
          ),
        ),
        const SizedBox(height: 16),
        Text(t.privacy, style: small),
        TextButton.icon(
          icon: const Icon(Icons.restart_alt),
          label: Text(t.reset),
          onPressed: () async {
            final confirmed = await showDialog<bool>(
              context: context,
              builder: (dialog) => AlertDialog(
                title: Text(t.reset),
                content: Text(t.resetPrompt),
                actions: [
                  TextButton(
                    onPressed: () => Navigator.pop(dialog, false),
                    child: Text(t.keep),
                  ),
                  FilledButton(
                    onPressed: () => Navigator.pop(dialog, true),
                    child: Text(t.reset),
                  ),
                ],
              ),
            );
            if (confirmed != true || !context.mounted) return;
            try {
              await book.api.post('/demo/reset');
              if (context.mounted) {
                book.onReset();
                context.go(AppPaths.home);
              }
            } catch (e) {
              if (context.mounted) {
                ScaffoldMessenger.of(
                  context,
                ).showSnackBar(SnackBar(content: Text(e.toString())));
              }
            }
          },
        ),
      ],
    );
  }
}
