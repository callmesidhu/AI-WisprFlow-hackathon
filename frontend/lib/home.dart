import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';
import 'components.dart';
import 'design.dart';
import 'motion.dart';
import 'notebook.dart';
import 'routes.dart';
import 'services/api.dart';

class Home extends StatefulWidget {
  const Home({super.key});

  @override
  State<Home> createState() => _HomeState();
}

class _HomeState extends State<Home> {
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
    final t = context.t;
    final book = Notebook.of(context);
    final compact = MediaQuery.sizeOf(context).width < 600;
    final today = DateFormat(
      'EEEE, d MMMM',
      book.preferences.ui.split('-').first,
    ).format(DateTime.now().toUtc().add(const Duration(hours: 5, minutes: 30)));

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        MotionIn(
          child: Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      t.welcome,
                      style: const TextStyle(
                        color: AshaColors.muted,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    const SizedBox(height: 3),
                    Text(today, style: small),
                  ],
                ),
              ),
              _ReadinessPill(
                ready: book.live,
                readyText: t.ready,
                unavailableText: t.unavailable,
              ),
            ],
          ),
        ),
        const SizedBox(height: 24),
        MotionIn(child: Heading(t.hero, sub: t.talkHint)),
        MotionIn(
          delay: const Duration(milliseconds: 70),
          child: _ConversationCard(
            ready: book.live,
            readyText: book.live ? t.ready : t.unavailable,
            title: t.talk,
            description: t.talkHint,
            onTap: () => context.go(AppPaths.conversationNew),
          ),
        ),
        const SizedBox(height: 12),
        MotionIn(
          delay: const Duration(milliseconds: 100),
          child: _QuickReportCard(
            title: t.quick,
            description: t.quickHint,
            onTap: () => context.go(AppPaths.quickReport),
          ),
        ),
        const SizedBox(height: 8),
        MotionIn(
          delay: const Duration(milliseconds: 120),
          child: Align(
            alignment: Alignment.centerLeft,
            child: TextButton.icon(
              onPressed: () => context.go(AppPaths.sampleConversation),
              icon: const MotionIcon(Icons.auto_stories_outlined, size: 19),
              label: Text(t.sample),
            ),
          ),
        ),
        const SizedBox(height: 24),
        MotionIn(
          delay: const Duration(milliseconds: 150),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Expanded(child: Text(t.today, style: title(27))),
              TextButton.icon(
                onPressed: reload,
                icon: const MotionIcon(Icons.refresh_rounded, size: 18),
                label: Text(t.retry),
              ),
            ],
          ),
        ),
        const SizedBox(height: 12),
        FuturePanel<dynamic>(
          future: dashboard!,
          retry: reload,
          builder: (data) {
            final d = data as Json;
            return Column(
              children: [
                Sheet(
                  padding: compact ? 14 : 20,
                  child: Row(
                    children: [
                      Expanded(
                        child: _Metric(
                          label: t.confirmed,
                          value: d['visits_today'],
                          icon: Icons.fact_check_outlined,
                          onTap: () => context.go(AppPaths.reports),
                        ),
                      ),
                      Container(
                        width: 1,
                        height: 74,
                        color: AshaColors.hairline,
                      ),
                      Expanded(
                        child: _Metric(
                          label: t.due,
                          value: d['due_today'],
                          icon: Icons.today_outlined,
                          onTap: () => context.go(AppPaths.followUps),
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 10),
                Material(
                  color: AshaColors.cream.withValues(alpha: 0.55),
                  borderRadius: BorderRadius.circular(14),
                  child: ListTile(
                    minVerticalPadding: 14,
                    leading: const MotionIcon(Icons.schedule_rounded, size: 23),
                    title: Text(
                      t.next,
                      style: const TextStyle(fontWeight: FontWeight.w600),
                    ),
                    subtitle: Text(
                      d['next'] == null
                          ? t.noNext
                          : '${d['next']['household_name']} · ${ist(d['next']['due_at_utc'])} IST',
                      style: small,
                    ),
                    trailing: const MotionIcon(Icons.arrow_forward_rounded),
                    onTap: () => context.go(AppPaths.followUps),
                  ),
                ),
              ],
            );
          },
        ),
        const SizedBox(height: 28),
        const Divider(),
        const SizedBox(height: 10),
        Row(
          children: [
            const Icon(
              Icons.shield_outlined,
              size: 18,
              color: AshaColors.muted,
            ),
            const SizedBox(width: 8),
            Expanded(child: Text(t.fiction, style: small)),
          ],
        ),
      ],
    );
  }
}

class _ReadinessPill extends StatelessWidget {
  const _ReadinessPill({
    required this.ready,
    required this.readyText,
    required this.unavailableText,
  });
  final bool ready;
  final String readyText;
  final String unavailableText;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 8),
    decoration: BoxDecoration(
      color: ready ? AshaColors.confirmedBg : AshaColors.pendingBg,
      borderRadius: BorderRadius.circular(99),
    ),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(
          ready ? Icons.check_circle_outline : Icons.info_outline,
          size: 16,
          color: ready ? AshaColors.confirmed : AshaColors.ink,
        ),
        const SizedBox(width: 7),
        Text(
          ready ? readyText : unavailableText,
          style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600),
        ),
      ],
    ),
  );
}

class _ConversationCard extends StatefulWidget {
  const _ConversationCard({
    required this.ready,
    required this.readyText,
    required this.title,
    required this.description,
    required this.onTap,
  });
  final bool ready;
  final String readyText;
  final String title;
  final String description;
  final VoidCallback onTap;

  @override
  State<_ConversationCard> createState() => _ConversationCardState();
}

class _ConversationCardState extends State<_ConversationCard> {
  bool hovering = false;

  @override
  Widget build(BuildContext context) => MouseRegion(
    onEnter: (_) => setState(() => hovering = true),
    onExit: (_) => setState(() => hovering = false),
    child: Material(
      color: AshaColors.ink,
      borderRadius: BorderRadius.circular(19),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: widget.onTap,
        child: AnimatedContainer(
          duration: MediaQuery.disableAnimationsOf(context)
              ? Duration.zero
              : const Duration(milliseconds: 200),
          curve: Curves.easeOutCubic,
          padding: EdgeInsets.all(hovering ? 25 : 24),
          decoration: BoxDecoration(
            border: Border.all(
              color: hovering ? AshaColors.muted : Colors.transparent,
            ),
            borderRadius: BorderRadius.circular(19),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  AnimatedContainer(
                    duration: const Duration(milliseconds: 180),
                    width: 52,
                    height: 52,
                    decoration: BoxDecoration(
                      color: AshaColors.cream,
                      shape: BoxShape.circle,
                      boxShadow: hovering
                          ? [
                              BoxShadow(
                                color: AshaColors.cream.withValues(alpha: 0.22),
                                blurRadius: 18,
                              ),
                            ]
                          : const [],
                    ),
                    child: const Center(
                      child: MotionIcon(Icons.mic_none_rounded, size: 25),
                    ),
                  ),
                  const Spacer(),
                  Text(
                    widget.readyText,
                    style: const TextStyle(
                      color: AshaColors.cream,
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(width: 7),
                  Icon(
                    widget.ready ? Icons.circle : Icons.circle_outlined,
                    color: widget.ready
                        ? AshaColors.confirmed
                        : AshaColors.pending,
                    size: 9,
                  ),
                ],
              ),
              const SizedBox(height: 22),
              Text(widget.title, style: title(29, color: AshaColors.white)),
              const SizedBox(height: 8),
              Text(
                widget.description,
                style: const TextStyle(
                  color: AshaColors.cream,
                  height: 1.55,
                  fontSize: 15,
                ),
              ),
              const SizedBox(height: 15),
              Row(
                mainAxisAlignment: MainAxisAlignment.end,
                children: [
                  Text(
                    context.t.startConversation,
                    style: TextStyle(
                      color: AshaColors.cream.withValues(alpha: 0.78),
                      fontSize: 14,
                      letterSpacing: 0.5,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  const SizedBox(width: 8),
                  const MotionIcon(
                    Icons.arrow_forward_rounded,
                    color: AshaColors.white,
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    ),
  );
}

class _QuickReportCard extends StatefulWidget {
  const _QuickReportCard({
    required this.title,
    required this.description,
    required this.onTap,
  });
  final String title;
  final String description;
  final VoidCallback onTap;

  @override
  State<_QuickReportCard> createState() => _QuickReportCardState();
}

class _QuickReportCardState extends State<_QuickReportCard> {
  bool hovering = false;

  @override
  Widget build(BuildContext context) => MouseRegion(
    onEnter: (_) => setState(() => hovering = true),
    onExit: (_) => setState(() => hovering = false),
    child: Material(
      color: hovering ? AshaColors.cream : AshaColors.white,
      borderRadius: BorderRadius.circular(15),
      child: InkWell(
        onTap: widget.onTap,
        borderRadius: BorderRadius.circular(15),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 180),
          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
          decoration: BoxDecoration(
            border: Border.all(color: AshaColors.borderSubtle),
            borderRadius: BorderRadius.circular(15),
          ),
          child: Row(
            children: [
              const MotionIcon(Icons.edit_note_rounded, size: 29),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(widget.title, style: title(22)),
                    const SizedBox(height: 3),
                    Text(widget.description, style: small),
                  ],
                ),
              ),
              const SizedBox(width: 8),
              const MotionIcon(Icons.arrow_forward_rounded),
            ],
          ),
        ),
      ),
    ),
  );
}

class _Metric extends StatelessWidget {
  const _Metric({
    required this.label,
    required this.value,
    required this.icon,
    required this.onTap,
  });
  final String label;
  final int value;
  final IconData icon;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => InkWell(
    onTap: onTap,
    borderRadius: BorderRadius.circular(10),
    child: Padding(
      padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 6),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          MotionIcon(icon, color: AshaColors.muted, size: 20),
          const SizedBox(height: 8),
          Text('$value', style: title(30)),
          Text(label, style: small),
        ],
      ),
    ),
  );
}
