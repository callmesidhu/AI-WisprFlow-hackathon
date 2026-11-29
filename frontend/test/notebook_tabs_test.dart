import 'package:ashasathi/notebook_tabs.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets(
    'narrow tab content uses the same left edge as full-width pages',
    (tester) async {
      await tester.binding.setSurfaceSize(const Size(390, 844));
      addTearDown(() => tester.binding.setSurfaceSize(null));
      await tester.pumpWidget(
        const MaterialApp(
          home: Scaffold(
            body: NotebookPage(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [Text('Follow-ups')],
              ),
            ),
          ),
        ),
      );
      expect(tester.getTopLeft(find.text('Follow-ups')).dx, 20);
    },
  );

  testWidgets('rapid changes paint one tab and keep each tab mounted', (
    tester,
  ) async {
    final index = ValueNotifier(0);
    addTearDown(index.dispose);
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ValueListenableBuilder<int>(
            valueListenable: index,
            builder: (context, selected, child) => NotebookTabs(
              index: selected,
              branches: const [
                Column(children: [Text('Home content'), TextField()]),
                Text('Reports content'),
                Text('Follow-ups content'),
                Text('Settings content'),
              ],
            ),
          ),
        ),
      ),
    );
    await tester.enterText(find.byType(TextField), 'keep this text');
    const labels = [
      'Home content',
      'Reports content',
      'Follow-ups content',
      'Settings content',
    ];
    for (final selected in [1, 2, 3, 0, 2, 0]) {
      index.value = selected;
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 30));
      for (var i = 0; i < labels.length; i++) {
        expect(
          find.text(labels[i]),
          i == selected ? findsOneWidget : findsNothing,
        );
        expect(find.text(labels[i], skipOffstage: false), findsOneWidget);
      }
    }
    await tester.pumpAndSettle();
    expect(find.text('keep this text'), findsOneWidget);
  });

  testWidgets('reduced motion displays the new tab in its final position', (
    tester,
  ) async {
    final index = ValueNotifier(0);
    addTearDown(index.dispose);
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: Builder(
            builder: (context) => MediaQuery(
              data: MediaQuery.of(context).copyWith(disableAnimations: true),
              child: ValueListenableBuilder<int>(
                valueListenable: index,
                builder: (context, selected, child) => NotebookTabs(
                  index: selected,
                  branches: const [Text('Home'), Text('Reports')],
                ),
              ),
            ),
          ),
        ),
      ),
    );
    final initial = tester.getTopLeft(find.text('Home'));
    index.value = 1;
    await tester.pump();
    expect(tester.getTopLeft(find.text('Reports')), initial);
    await tester.pump(const Duration(milliseconds: 70));
    expect(tester.getTopLeft(find.text('Reports')), initial);
  });
}
