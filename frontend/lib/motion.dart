import 'dart:async';
import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';

/// A small, reduced-motion-aware entrance used to give the landing page a
/// gentle sense of hierarchy without leaving anything continuously animated.
class MotionIn extends StatefulWidget {
  const MotionIn({super.key, required this.child, this.delay = Duration.zero});

  final Widget child;
  final Duration delay;

  @override
  State<MotionIn> createState() => _MotionInState();
}

class _MotionInState extends State<MotionIn>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 420),
  );
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    if (widget.delay == Duration.zero) {
      _controller.forward();
    } else {
      _timer = Timer(widget.delay, () {
        if (mounted) _controller.forward();
      });
    }
  }

  @override
  void dispose() {
    _timer?.cancel();
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (MediaQuery.disableAnimationsOf(context)) return widget.child;
    return FadeTransition(
      opacity: CurvedAnimation(parent: _controller, curve: Curves.easeOutCubic),
      child: AnimatedBuilder(
        animation: _controller,
        child: widget.child,
        builder: (context, child) => Transform.translate(
          offset: Offset(0, 14 * (1 - _controller.value)),
          child: child,
        ),
      ),
    );
  }
}

/// Adds a quiet hover/selection response to semantic controls and their icons.
class MotionIcon extends StatefulWidget {
  const MotionIcon(
    this.icon, {
    super.key,
    this.size = 22,
    this.color,
    this.selected = false,
  });

  final IconData icon;
  final double size;
  final Color? color;
  final bool selected;

  @override
  State<MotionIcon> createState() => _MotionIconState();
}

class _MotionIconState extends State<MotionIcon> {
  bool hovering = false;

  @override
  Widget build(BuildContext context) => MouseRegion(
    onEnter: (_) => setState(() => hovering = true),
    onExit: (_) => setState(() => hovering = false),
    child: AnimatedScale(
      scale: hovering || widget.selected ? 1.08 : 1,
      duration: MediaQuery.disableAnimationsOf(context)
          ? Duration.zero
          : const Duration(milliseconds: 180),
      curve: Curves.easeOutCubic,
      child: Icon(widget.icon, size: widget.size, color: widget.color),
    ),
  );
}

/// Uses Flutter's scroll controller for eased wheel scrolling on desktop while
/// keeping touch scrolling native. The listener is inside the viewport so it
/// can claim the pointer signal before the platform's immediate wheel handler.
class EasedScrollBody extends StatelessWidget {
  const EasedScrollBody({
    super.key,
    required this.controller,
    required this.child,
  });

  final ScrollController controller;
  final Widget child;

  @override
  Widget build(BuildContext context) => Listener(
    onPointerSignal: (event) {
      if (event is! PointerScrollEvent || !controller.hasClients) return;
      GestureBinding.instance.pointerSignalResolver.register(event, (resolved) {
        if (resolved is! PointerScrollEvent || !controller.hasClients) return;
        final position = controller.position;
        final target = (position.pixels + resolved.scrollDelta.dy)
            .clamp(position.minScrollExtent, position.maxScrollExtent)
            .toDouble();
        if (MediaQuery.disableAnimationsOf(context)) {
          controller.jumpTo(target);
        } else {
          controller.animateTo(
            target,
            duration: const Duration(milliseconds: 220),
            curve: Curves.easeOutCubic,
          );
        }
      });
    },
    child: child,
  );
}
