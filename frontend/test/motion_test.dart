import 'package:ashasathi/motion.dart';
import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('desktop wheel input moves the page with eased scrolling', (
    tester,
  ) async {
    final controller = ScrollController();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: SingleChildScrollView(
            controller: controller,
            child: EasedScrollBody(
              controller: controller,
              child: const SizedBox(height: 1800, width: 500),
            ),
          ),
        ),
      ),
    );

    tester.binding.handlePointerEvent(
      const PointerScrollEvent(
        position: Offset(100, 100),
        scrollDelta: Offset(0, 120),
      ),
    );
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 260));

    expect(controller.offset, greaterThan(0));
    expect(controller.offset, lessThanOrEqualTo(120));
    controller.dispose();
  });
}
