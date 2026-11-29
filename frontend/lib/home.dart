import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';
import 'components.dart';
import 'design.dart';
import 'notebook.dart';
import 'services/api.dart';

class Home extends StatefulWidget {
  const Home({super.key});
  @override
  State<Home> createState() => _Home();
}

class _Home extends State<Home> {
  Future<dynamic>? dashboard;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    dashboard ??= Notebook.of(context).api.get('/dashboard');
  }

  void reload() =>
      setState(() => dashboard = Notebook.of(context).api.get('/dashboard'));
  @override
  Widget build(BuildContext context) {
    final t = context.t, book = Notebook.of(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Wrap(
          spacing: 16,
          runSpacing: 4,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            Text(
              t.welcome,
              style: const TextStyle(
                color: AshaColors.muted,
                fontWeight: FontWeight.w600,
              ),
            ),
            Text(
              DateFormat(
                'EEE, d MMM',
                book.preferences.ui.split('-').first,
              ).format(
                DateTime.now().toUtc().add(
                  const Duration(hours: 5, minutes: 30),
                ),
              ),
              style: small,
            ),
          ],
        ),
        const SizedBox(height: 8),
        Heading(t.hero),
        Semantics(
          button: true,
          child: Material(
            color: AshaColors.ink,
            borderRadius: BorderRadius.circular(16),
            clipBehavior: Clip.antiAlias,
            child: InkWell(
              onTap: () => context.go('/conversation/new'),
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Container(
                          padding: const EdgeInsets.all(10),
                          decoration: const BoxDecoration(
                            color: AshaColors.cream,
                            shape: BoxShape.circle,
                          ),
                          child: const Icon(
                            Icons.mic_none_rounded,
                            color: AshaColors.ink,
                            size: 27,
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Text(
                            book.live ? t.ready : t.unavailable,
                            textAlign: TextAlign.end,
                            style: const TextStyle(
                              fontSize: 13,
                              color: AshaColors.cream,
                            ),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 18),
                    Text(t.talk, style: title(30, color: AshaColors.white)),
                    const SizedBox(height: 8),
                    Text(
                      t.talkHint,
                      style: const TextStyle(
                        color: AshaColors.cream,
                        height: 1.5,
                      ),
                    ),
                    const SizedBox(height: 16),
                    const Align(
                      alignment: Alignment.centerRight,
                      child: Icon(Icons.arrow_forward, color: AshaColors.white),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
        const SizedBox(height: 12),
        Material(
          color: AshaColors.cream,
          borderRadius: BorderRadius.circular(14),
          child: ListTile(
            contentPadding: const EdgeInsets.symmetric(
              horizontal: 20,
              vertical: 10,
            ),
            leading: const Icon(Icons.edit_note, size: 30),
            title: Text(t.quick, style: title(23)),
            subtitle: Text(t.quickHint, style: small),
            trailing: const Icon(Icons.arrow_forward),
            onTap: () => context.go('/quick-report'),
          ),
        ),
        TextButton.icon(
          onPressed: () => context.go('/conversation/new?mode=sample'),
          icon: const Icon(Icons.auto_stories_outlined, size: 18),
          label: Text(t.sample),
        ),
        const SizedBox(height: 16),
        Text(t.today, style: title(25)),
        const SizedBox(height: 12),
        FuturePanel<dynamic>(
          future: dashboard!,
          retry: reload,
          builder: (data) {
            final d = data as Json;
            Widget metric(
              String label,
              int value,
              IconData icon,
              String path,
            ) => Expanded(
              child: InkWell(
                onTap: () => context.go(path),
                child: Padding(
                  padding: const EdgeInsets.all(8),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Icon(icon, color: AshaColors.muted, size: 20),
                      const SizedBox(height: 8),
                      Text('$value', style: title(30)),
                      Text(label, style: small),
                    ],
                  ),
                ),
              ),
            );
            return Column(
              children: [
                Sheet(
                  padding: 12,
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      metric(
                        t.confirmed,
                        d['visits_today'],
                        Icons.fact_check_outlined,
                        '/reports',
                      ),
                      metric(
                        t.due,
                        d['due_today'],
                        Icons.today_outlined,
                        '/follow-ups',
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: const Icon(Icons.schedule_outlined),
                  title: Text(t.next),
                  subtitle: Text(
                    d['next'] == null
                        ? t.noNext
                        : '${d['next']['household_name']} · ${ist(d['next']['due_at_utc'])} IST',
                  ),
                  onTap: () => context.go('/follow-ups'),
                ),
              ],
            );
          },
        ),
        const Divider(),
        Text(t.fiction, style: small),
      ],
    );
  }
}
