import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'design.dart';
import 'motion.dart';
import 'routes.dart';

class LandingPage extends StatefulWidget {
  const LandingPage({super.key});

  @override
  State<LandingPage> createState() => _LandingPageState();
}

class _LandingPageState extends State<LandingPage> {
  final ScrollController _scrollController = ScrollController();

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final t = context.t;
    final wide = MediaQuery.sizeOf(context).width >= 820;

    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          controller: _scrollController,
          physics: const ClampingScrollPhysics(),
          child: EasedScrollBody(
            controller: _scrollController,
            child: Align(
              alignment: Alignment.topCenter,
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 1180),
                child: Padding(
                  padding: EdgeInsets.fromLTRB(
                    wide ? 48 : 20,
                    20,
                    wide ? 48 : 20,
                    36,
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _LandingHeader(wide: wide),
                      SizedBox(height: wide ? 76 : 48),
                      MotionIn(
                        child: wide
                            ? Row(
                                crossAxisAlignment: CrossAxisAlignment.center,
                                children: [
                                  Expanded(flex: 6, child: _HeroCopy()),
                                  const SizedBox(width: 56),
                                  const Expanded(
                                    flex: 5,
                                    child: _VoiceWorkflowCard(),
                                  ),
                                ],
                              )
                            : const Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  _HeroCopy(),
                                  SizedBox(height: 32),
                                  _VoiceWorkflowCard(),
                                ],
                              ),
                      ),
                      SizedBox(height: wide ? 88 : 60),
                      MotionIn(
                        delay: const Duration(milliseconds: 80),
                        child: _SectionHeading(
                          eyebrow: t.landingEyebrow,
                          title: t.landingTitle,
                          description: t.landingDetail,
                        ),
                      ),
                      const SizedBox(height: 22),
                      MotionIn(
                        delay: const Duration(milliseconds: 120),
                        child: _WorkflowSteps(wide: wide),
                      ),
                      const SizedBox(height: 50),
                      MotionIn(
                        delay: const Duration(milliseconds: 160),
                        child: _StartNotebookCard(),
                      ),
                      const SizedBox(height: 26),
                      Row(
                        children: [
                          const Icon(
                            Icons.shield_outlined,
                            size: 18,
                            color: AshaColors.muted,
                          ),
                          const SizedBox(width: 8),
                          Expanded(child: Text(t.fiction, style: small)),
                          if (wide)
                            TextButton.icon(
                              onPressed: () => context.go(AppPaths.settings),
                              icon: const MotionIcon(
                                Icons.tune_rounded,
                                size: 19,
                              ),
                              label: Text(t.settings),
                            ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class _LandingHeader extends StatelessWidget {
  const _LandingHeader({required this.wide});
  final bool wide;

  @override
  Widget build(BuildContext context) {
    final t = context.t;
    final largeText = MediaQuery.textScalerOf(context).scale(1) > 1.3;
    final brand = InkWell(
      onTap: () => context.go(AppPaths.landing),
      borderRadius: BorderRadius.circular(12),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          ClipRRect(
            borderRadius: BorderRadius.circular(8),
            child: Image.asset('assets/monogram.png', width: 42, height: 42),
          ),
          const SizedBox(width: 11),
          Text(
            'AshaSathi',
            style: title(
              wide
                  ? 25
                  : largeText
                  ? 14
                  : 20,
            ),
          ),
        ],
      ),
    );

    if (largeText && !wide) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          brand,
          const SizedBox(height: 10),
          Align(
            alignment: Alignment.centerRight,
            child: FilledButton(
              onPressed: () => context.go(AppPaths.home),
              child: Text(t.home),
            ),
          ),
        ],
      );
    }

    if (!wide) {
      return Row(
        children: [
          Expanded(child: brand),
          FilledButton(
            onPressed: () => context.go(AppPaths.home),
            child: Text(t.home),
          ),
        ],
      );
    }

    if (largeText) {
      return Wrap(
        alignment: WrapAlignment.spaceBetween,
        crossAxisAlignment: WrapCrossAlignment.center,
        runSpacing: 10,
        spacing: 16,
        children: [
          brand,
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              TextButton.icon(
                onPressed: () => context.go(AppPaths.settings),
                icon: const MotionIcon(Icons.tune_rounded, size: 19),
                label: Text(t.settings),
              ),
              FilledButton.icon(
                onPressed: () => context.go(AppPaths.home),
                icon: const MotionIcon(
                  Icons.arrow_forward_rounded,
                  size: 19,
                  color: AshaColors.white,
                ),
                label: Text(t.start),
              ),
            ],
          ),
        ],
      );
    }

    return Row(
      children: [
        Expanded(child: brand),
        TextButton.icon(
          onPressed: () => context.go(AppPaths.settings),
          icon: const MotionIcon(Icons.tune_rounded, size: 19),
          label: Text(t.settings),
        ),
        const SizedBox(width: 8),
        FilledButton.icon(
          onPressed: () => context.go(AppPaths.home),
          icon: const MotionIcon(
            Icons.arrow_forward_rounded,
            size: 19,
            color: AshaColors.white,
          ),
          label: Text(t.start),
        ),
      ],
    );
  }
}

class _HeroCopy extends StatelessWidget {
  const _HeroCopy();

  @override
  Widget build(BuildContext context) {
    final t = context.t;
    final compact = MediaQuery.sizeOf(context).width < 600;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 13, vertical: 9),
          decoration: BoxDecoration(
            color: AshaColors.cream,
            borderRadius: BorderRadius.circular(99),
          ),
          child: Text(
            t.landingTag,
            style: const TextStyle(
              fontSize: 14,
              fontWeight: FontWeight.w700,
              color: AshaColors.ink,
            ),
          ),
        ),
        const SizedBox(height: 22),
        Text(t.landingHeadline, style: title(compact ? 38 : 58)),
        const SizedBox(height: 16),
        Text(
          t.landingDetail,
          style: const TextStyle(
            color: AshaColors.muted,
            fontSize: 19,
            height: 1.6,
          ),
        ),
        const SizedBox(height: 28),
        Wrap(
          spacing: 12,
          runSpacing: 10,
          children: [
            FilledButton.icon(
              onPressed: () => context.go(AppPaths.home),
              icon: const Icon(Icons.menu_book_rounded),
              label: Text(t.notebook),
            ),
            OutlinedButton.icon(
              onPressed: () => context.go(AppPaths.sampleConversation),
              icon: const Icon(Icons.play_circle_outline_rounded),
              label: Text(t.sample),
            ),
          ],
        ),
      ],
    );
  }
}

class _VoiceWorkflowCard extends StatelessWidget {
  const _VoiceWorkflowCard();

  @override
  Widget build(BuildContext context) {
    final t = context.t;
    final steps = [
      (Icons.graphic_eq_rounded, t.landingSpeak),
      (Icons.fact_check_outlined, t.landingReview),
      (Icons.task_alt_rounded, t.approve),
    ];
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(28),
      decoration: BoxDecoration(
        color: AshaColors.ink,
        borderRadius: BorderRadius.circular(24),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 58,
            height: 58,
            decoration: const BoxDecoration(
              color: AshaColors.cream,
              shape: BoxShape.circle,
            ),
            child: const Center(
              child: MotionIcon(
                Icons.mic_none_rounded,
                size: 28,
                color: AshaColors.ink,
              ),
            ),
          ),
          const SizedBox(height: 25),
          Text(t.talk, style: title(30, color: AshaColors.white)),
          const SizedBox(height: 8),
          Text(
            t.talkHint,
            style: const TextStyle(
              color: AshaColors.cream,
              fontSize: 17,
              height: 1.55,
            ),
          ),
          const SizedBox(height: 22),
          for (var i = 0; i < steps.length; i++) ...[
            Row(
              children: [
                Icon(steps[i].$1, color: AshaColors.cream, size: 21),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    steps[i].$2,
                    style: const TextStyle(
                      color: AshaColors.white,
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
                Text(
                  '0${i + 1}',
                  style: const TextStyle(
                    color: AshaColors.sand,
                    fontSize: 14,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
            if (i < steps.length - 1)
              const Padding(
                padding: EdgeInsets.only(left: 10, top: 5, bottom: 5),
                child: SizedBox(
                  height: 13,
                  child: VerticalDivider(color: AshaColors.muted, thickness: 1),
                ),
              ),
          ],
        ],
      ),
    );
  }
}

class _SectionHeading extends StatelessWidget {
  const _SectionHeading({
    required this.eyebrow,
    required this.title,
    required this.description,
  });
  final String eyebrow;
  final String title;
  final String description;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(
        eyebrow,
        style: const TextStyle(
          fontSize: 14,
          fontWeight: FontWeight.w700,
          color: AshaColors.muted,
        ),
      ),
      const SizedBox(height: 8),
      Text(title, style: titleStyle),
      const SizedBox(height: 6),
      Text(description, style: small),
    ],
  );

  TextStyle get titleStyle => titleText(30);

  TextStyle titleText(double size) => TextStyle(
    fontFamily: 'Inter',
    fontSize: size,
    fontWeight: FontWeight.w700,
    height: 1.2,
    color: AshaColors.ink,
  );
}

class _WorkflowSteps extends StatelessWidget {
  const _WorkflowSteps({required this.wide});
  final bool wide;

  @override
  Widget build(BuildContext context) {
    final t = context.t;
    final steps = [
      (Icons.graphic_eq_rounded, t.landingSpeak, t.landingSpeakDetail),
      (Icons.fact_check_outlined, t.landingReview, t.landingReviewDetail),
      (Icons.event_available_outlined, t.landingFollow, t.landingFollowDetail),
    ];
    final cards = [
      for (var i = 0; i < steps.length; i++)
        _StepCard(
          number: '0${i + 1}',
          icon: steps[i].$1,
          heading: steps[i].$2,
          detail: steps[i].$3,
        ),
    ];
    if (!wide) {
      return Column(
        children: [
          for (final card in cards) ...[card, const SizedBox(height: 10)],
        ],
      );
    }
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(child: cards[0]),
        const SizedBox(width: 14),
        Expanded(child: cards[1]),
        const SizedBox(width: 14),
        Expanded(child: cards[2]),
      ],
    );
  }
}

class _StepCard extends StatelessWidget {
  const _StepCard({
    required this.number,
    required this.icon,
    required this.heading,
    required this.detail,
  });
  final String number;
  final IconData icon;
  final String heading;
  final String detail;

  @override
  Widget build(BuildContext context) => Container(
    width: double.infinity,
    padding: const EdgeInsets.all(20),
    decoration: BoxDecoration(
      color: AshaColors.white,
      borderRadius: BorderRadius.circular(16),
      border: Border.all(color: AshaColors.borderSubtle),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Container(
              width: 42,
              height: 42,
              decoration: const BoxDecoration(
                color: AshaColors.cream,
                shape: BoxShape.circle,
              ),
              child: Center(child: MotionIcon(icon, size: 21)),
            ),
            const Spacer(),
            Text(number, style: mono),
          ],
        ),
        const SizedBox(height: 17),
        Text(heading, style: title(20)),
        const SizedBox(height: 7),
        Text(detail, style: small),
      ],
    ),
  );
}

class _StartNotebookCard extends StatelessWidget {
  const _StartNotebookCard();

  @override
  Widget build(BuildContext context) {
    final t = context.t;
    return LayoutBuilder(
      builder: (context, constraints) {
        final copy = Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(t.landingTitle, style: title(25)),
            const SizedBox(height: 6),
            Text(t.landingDetail, style: small),
          ],
        );
        final action = FilledButton(
          onPressed: () => context.go(AppPaths.home),
          child: Text(t.start),
        );
        return Container(
          width: double.infinity,
          padding: const EdgeInsets.all(24),
          decoration: BoxDecoration(
            color: AshaColors.cream,
            borderRadius: BorderRadius.circular(18),
          ),
          child: constraints.maxWidth < 560
              ? Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [copy, const SizedBox(height: 14), action],
                )
              : Row(
                  children: [
                    Expanded(child: copy),
                    const SizedBox(width: 14),
                    action,
                  ],
                ),
        );
      },
    );
  }
}

class RouteNotFound extends StatelessWidget {
  const RouteNotFound({super.key});

  @override
  Widget build(BuildContext context) => Scaffold(
    body: Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 480),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(context.t.notebook, style: title(36)),
              const SizedBox(height: 10),
              const Text(
                'This page is not available. Return to AshaSathi to continue.',
                style: TextStyle(fontSize: 17, height: 1.55),
              ),
              const SizedBox(height: 18),
              FilledButton.icon(
                onPressed: () => context.go(AppPaths.landing),
                icon: const Icon(Icons.home_rounded),
                label: Text(context.t.home),
              ),
            ],
          ),
        ),
      ),
    ),
  );
}
