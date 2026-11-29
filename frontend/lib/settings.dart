import 'package:flutter/material.dart';
import 'components.dart';
import 'design.dart';
import 'notebook.dart';
import 'preferences.dart';

class LanguageField extends StatelessWidget {
  const LanguageField(this.label, this.value, this.change, {super.key});
  final String label, value;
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
                LanguageField(t.inLang, p.input, (v) => p.set('input', v)),
                LanguageField(t.outLang, p.output, (v) => p.set('output', v)),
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
              Text(book.live ? t.ready : t.unavailable, style: title(22)),
              const SizedBox(height: 8),
              Text(
                book.live
                    ? 'Sarvam AI · Saaras v4 / Bulbul v3 / Sarvam-105B / Sarvam Translate'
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
      ],
    );
  }
}
