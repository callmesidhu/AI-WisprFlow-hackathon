import 'package:ashasathi/design.dart';
import 'package:ashasathi/landing.dart';
import 'package:ashasathi/l10n/strings.dart';
import 'package:ashasathi/routes.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';

void main() {
  for (final size in [const Size(390, 844), const Size(1440, 900)]) {
    testWidgets('landing page lays out at ${size.width.toInt()}px', (
      tester,
    ) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);

      final router = GoRouter(
        initialLocation: AppPaths.landing,
        routes: [
          GoRoute(
            path: AppPaths.landing,
            builder: (context, state) => const LandingPage(),
          ),
        ],
      );
      addTearDown(router.dispose);

      await tester.pumpWidget(
        MaterialApp.router(
          theme: notebookTheme(),
          routerConfig: router,
          localizationsDelegates: Strings.localizationsDelegates,
          supportedLocales: Strings.supportedLocales,
        ),
      );
      await tester.pumpAndSettle();

      expect(find.text('AshaSathi'), findsOneWidget);
      expect(
        find.text('One voice. Every language. Better care.'),
        findsOneWidget,
      );
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('landing page remains usable with 200% text scaling', (
    tester,
  ) async {
    tester.view.devicePixelRatio = 1;
    tester.view.physicalSize = const Size(390, 844);
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final router = GoRouter(
      initialLocation: AppPaths.landing,
      routes: [
        GoRoute(
          path: AppPaths.landing,
          builder: (context, state) => const LandingPage(),
        ),
      ],
    );
    addTearDown(router.dispose);

    await tester.pumpWidget(
      MaterialApp.router(
        theme: notebookTheme(),
        routerConfig: router,
        localizationsDelegates: Strings.localizationsDelegates,
        supportedLocales: Strings.supportedLocales,
        builder: (context, child) => MediaQuery(
          data: MediaQuery.of(
            context,
          ).copyWith(textScaler: TextScaler.linear(2)),
          child: child!,
        ),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('AshaSathi'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
