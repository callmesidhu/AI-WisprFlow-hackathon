import 'package:flutter/material.dart';

import 'design.dart';

/// Retains each tab's navigator while painting only the selected tab.
class NotebookTabs extends StatefulWidget {
  const NotebookTabs({super.key, required this.index, required this.branches});

  final int index;
  final List<Widget> branches;

  @override
  State<NotebookTabs> createState() => _NotebookTabsState();
}

class _NotebookTabsState extends State<NotebookTabs>
    with SingleTickerProviderStateMixin {
  late final entrance = AnimationController(
    vsync: this,
    value: 1,
    duration: const Duration(milliseconds: 220),
  );

  @override
  void didUpdateWidget(NotebookTabs oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.index != widget.index) {
      if (MediaQuery.disableAnimationsOf(context)) {
        entrance.value = 1;
      } else {
        entrance.forward(from: 0);
      }
    }
  }

  @override
  void dispose() {
    entrance.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ClipRect(
    child: ColoredBox(
      color: AshaColors.bg,
      child: Stack(
        fit: StackFit.expand,
        children: [
          for (var index = 0; index < widget.branches.length; index++)
            Offstage(
              offstage: index != widget.index,
              child: TickerMode(
                enabled: index == widget.index,
                child: ExcludeFocus(
                  excluding: index != widget.index,
                  child: AnimatedBuilder(
                    animation: index == widget.index
                        ? entrance
                        : kAlwaysCompleteAnimation,
                    child: RepaintBoundary(child: widget.branches[index]),
                    builder: (context, child) {
                      final progress = MediaQuery.disableAnimationsOf(context)
                          ? 1.0
                          : Curves.easeOutCubic.transform(entrance.value);
                      return Transform.translate(
                        offset: Offset(0, 7 * (1 - progress)),
                        child: child,
                      );
                    },
                  ),
                ),
              ),
            ),
        ],
      ),
    ),
  );
}

/// Each route owns its viewport, including its scroll position and focus.
class NotebookPage extends StatelessWidget {
  const NotebookPage({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    final wide = MediaQuery.sizeOf(context).width >= 1024;
    return ColoredBox(
      color: AshaColors.bg,
      child: SingleChildScrollView(
        primary: false,
        physics: const ClampingScrollPhysics(),
        padding: EdgeInsets.fromLTRB(
          wide ? 40 : 20,
          wide ? 32 : 24,
          wide ? 40 : 20,
          40,
        ),
        child: Align(
          alignment: Alignment.topCenter,
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 900),
            child: SizedBox(width: double.infinity, child: child),
          ),
        ),
      ),
    );
  }
}
