import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'design.dart';

String ist(String value) => DateFormat('d MMM yyyy · HH:mm').format(
  DateTime.parse(value).toUtc().add(const Duration(hours: 5, minutes: 30)),
);

String visitWhen(Map<String, dynamic> record) =>
    record['visit_time_precision'] == 'minute'
    ? '${ist(record['visit_at'])} IST'
    : record['visit_day'] as String;

class Sheet extends StatelessWidget {
  const Sheet({
    super.key,
    required this.child,
    this.color = AshaColors.white,
    this.padding = 20,
  });
  final Widget child;
  final Color color;
  final double padding;
  @override
  Widget build(BuildContext context) => Container(
    width: double.infinity,
    padding: EdgeInsets.all(padding),
    decoration: BoxDecoration(
      color: color,
      border: Border.all(color: AshaColors.borderSubtle),
      borderRadius: BorderRadius.circular(16),
    ),
    child: child,
  );
}

class Heading extends StatelessWidget {
  const Heading(this.text, {super.key, this.sub});
  final String text;
  final String? sub;
  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(
        text,
        style: title(MediaQuery.sizeOf(context).width < 600 ? 32 : 44),
      ),
      if (sub != null) ...[const SizedBox(height: 8), Text(sub!, style: small)],
      const SizedBox(height: 24),
    ],
  );
}

class Trouble extends StatelessWidget {
  const Trouble(this.error, {super.key, this.retry});
  final Object error;
  final VoidCallback? retry;
  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    child: Sheet(
      color: AshaColors.overdueBg,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(error.toString()),
          if (retry != null)
            TextButton.icon(
              onPressed: retry,
              icon: const Icon(Icons.refresh),
              label: Text(context.t.retry),
            ),
        ],
      ),
    ),
  );
}

class FuturePanel<T> extends StatelessWidget {
  const FuturePanel({
    super.key,
    required this.future,
    required this.builder,
    required this.retry,
  });
  final Future<T> future;
  final Widget Function(T) builder;
  final VoidCallback retry;
  @override
  Widget build(BuildContext context) => FutureBuilder<T>(
    future: future,
    builder: (c, s) {
      if (s.connectionState != ConnectionState.done) {
        return const LinearProgressIndicator(minHeight: 2);
      }
      if (s.hasError) return Trouble(s.error!, retry: retry);
      return builder(s.data as T);
    },
  );
}
