import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'components.dart';
import 'design.dart';
import 'notebook.dart';
import 'routes.dart';
import 'services/api.dart';

class Entries extends StatefulWidget {
  const Entries({super.key, required this.tasks});
  final bool tasks;
  @override
  State<Entries> createState() => _Entries();
}

class _Entries extends State<Entries> {
  final search = TextEditingController();
  List<Json> rows = [];
  bool busy = false, more = false;
  int? generation;
  String query = '';
  Object? error;
  int epoch = 0;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final current = Notebook.of(context).generation;
    if (generation != current) {
      if (generation != null) {
        query = '';
        search.clear();
      }
      generation = current;
      fetch();
    }
  }

  @override
  void dispose() {
    search.dispose();
    super.dispose();
  }

  Future<void> fetch({bool append = false}) async {
    final id = ++epoch;
    setState(() {
      busy = true;
      error = null;
      if (!append) rows = [];
    });
    final validDate = RegExp(r'^\d{4}-\d{2}-\d{2}$').hasMatch(query);
    final filter = validDate ? 'day' : 'q';
    final path = widget.tasks ? '/followups' : '/reports';
    try {
      final result =
          await Notebook.of(context).api.get(
                '$path?limit=30&offset=${rows.length}${widget.tasks ? '' : '&$filter=${Uri.encodeQueryComponent(query)}'}',
              )
              as List;
      if (mounted && id == epoch) {
        setState(() {
          rows = [...rows, ...result.cast<Json>()];
          more = result.length == 30;
        });
      }
    } catch (e) {
      if (mounted && id == epoch) setState(() => error = e);
    } finally {
      if (mounted && id == epoch) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = context.t, now = DateTime.now().toUtc();
    String group(Json r) {
      if (r['status'] == 'completed') return t.completed;
      final due = DateTime.parse(r['due_at_utc']).toUtc();
      if (due.isBefore(now)) return t.overdue;
      return ist(r['due_at_utc']).split(' · ').first ==
              ist(now.toIso8601String()).split(' · ').first
          ? t.due
          : t.upcoming;
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Heading(widget.tasks ? t.followups : t.reports, sub: t.fiction),
        if (!widget.tasks)
          TextField(
            controller: search,
            textInputAction: TextInputAction.search,
            onSubmitted: (v) {
              query = v.trim();
              fetch();
            },
            decoration: InputDecoration(
              labelText: t.search,
              suffixIcon: IconButton(
                tooltip: t.search,
                icon: const Icon(Icons.search),
                onPressed: () {
                  query = search.text.trim();
                  fetch();
                },
              ),
            ),
          ),
        SizedBox(
          height: 4,
          child: busy ? const LinearProgressIndicator() : null,
        ),
        if (error != null) Trouble(error!, retry: fetch),
        const SizedBox(height: 16),
        if (!widget.tasks) ...[
          if (rows.isEmpty && !busy && error == null)
            Sheet(child: Text(query.isEmpty ? t.noReports : t.noMatch)),
          for (final r in rows)
            Card(
              elevation: 0,
              color: AshaColors.white,
              child: ListTile(
                leading: const Icon(Icons.menu_book_outlined),
                title: Text(r['household_name'], style: title(20)),
                subtitle: Text(
                  [
                    r['area'],
                    visitWhen(r),
                  ].where((value) => value != '').join(' · '),
                ),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => context.go(AppPaths.report(r['_id'])),
              ),
            ),
        ],
        if (widget.tasks)
          for (final section in [
            t.overdue,
            t.due,
            t.upcoming,
            t.completed,
          ]) ...[
            Text(section, style: title(22)),
            const SizedBox(height: 8),
            if (!busy && error == null && !rows.any((r) => group(r) == section))
              Text(t.noTasks, style: small),
            for (final r in rows.where((r) => group(r) == section))
              Sheet(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      [
                        r['household_name'],
                        r['area'],
                      ].where((value) => value != '').join(' · '),
                      style: title(20),
                    ),
                    Text(r['reason_en']),
                    Text('${ist(r['due_at_utc'])} IST', style: mono),
                  ],
                ),
              ),
            const SizedBox(height: 20),
          ],
        if (more)
          OutlinedButton(
            onPressed: busy ? null : () => fetch(append: true),
            child: Text(t.more),
          ),
        const SizedBox(height: 16),
        OutlinedButton.icon(
          onPressed: () => context.go(AppPaths.conversationNew),
          icon: const Icon(Icons.mic_none),
          label: Text(t.talk),
        ),
      ],
    );
  }
}
