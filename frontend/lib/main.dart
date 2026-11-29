import 'package:flutter/material.dart';
import 'package:flutter_web_plugins/url_strategy.dart';
import 'package:go_router/go_router.dart';
import 'components.dart';
import 'conversation.dart';
import 'design.dart';
import 'home.dart';
import 'landing.dart';
import 'l10n/strings.dart';
import 'lists.dart';
import 'notebook.dart';
import 'preferences.dart';
import 'report.dart';
import 'routes.dart';
import 'services/api.dart';
import 'settings.dart';
import 'shell.dart';

Page<void> _fadeFromTopPage(
  BuildContext context,
  GoRouterState state,
  Widget child,
) {
  final reducedMotion = MediaQuery.disableAnimationsOf(context);
  return CustomTransitionPage<void>(
    key: state.pageKey,
    child: child,
    transitionDuration: reducedMotion
        ? Duration.zero
        : const Duration(milliseconds: 360),
    reverseTransitionDuration: reducedMotion
        ? Duration.zero
        : const Duration(milliseconds: 240),
    transitionsBuilder: (context, animation, secondaryAnimation, child) {
      final eased = CurvedAnimation(
        parent: animation,
        curve: Curves.easeOutCubic,
        reverseCurve: Curves.easeInCubic,
      );
      return FadeTransition(
        opacity: eased,
        child: SlideTransition(
          position: Tween<Offset>(
            begin: const Offset(0, -0.035),
            end: Offset.zero,
          ).animate(eased),
          child: child,
        ),
      );
    },
  );
}

void main() {
  usePathUrlStrategy();
  runApp(const AshaSathi());
}

class AshaSathi extends StatefulWidget {
  const AshaSathi({super.key});
  @override
  State<AshaSathi> createState() => _AshaSathi();
}

class _AshaSathi extends State<AshaSathi> {
  final api = Api(), prefs = Preferences();
  late final GoRouter router;
  late Future<Json> boot;
  Future<Json> open() async {
    await api.open();
    return await api.get('/capabilities') as Json;
  }

  @override
  void initState() {
    super.initState();
    boot = open();
    router = GoRouter(
      errorBuilder: (context, state) => const RouteNotFound(),
      routes: [
        GoRoute(
          path: AppPaths.landing,
          pageBuilder: (context, state) =>
              _fadeFromTopPage(context, state, const LandingPage()),
        ),
        ShellRoute(
          pageBuilder: (context, state, child) => _fadeFromTopPage(
            context,
            state,
            Shell(path: state.uri.toString(), child: child),
          ),
          routes: [
            GoRoute(
              path: AppPaths.home,
              pageBuilder: (context, state) =>
                  _fadeFromTopPage(context, state, const Home()),
            ),
            GoRoute(
              path: AppPaths.settings,
              pageBuilder: (context, state) =>
                  _fadeFromTopPage(context, state, const Settings()),
            ),
            GoRoute(
              path: AppPaths.quickReport,
              pageBuilder: (context, state) => _fadeFromTopPage(
                context,
                state,
                const Conversation(
                  key: ValueKey('quick'),
                  id: 'new',
                  quick: true,
                ),
              ),
            ),
            GoRoute(
              path: AppPaths.conversationPattern,
              pageBuilder: (context, state) => _fadeFromTopPage(
                context,
                state,
                Conversation(
                  key: ValueKey(state.uri.toString()),
                  id: state.pathParameters['id']!,
                  mode: state.uri.queryParameters['mode'] == 'sample'
                      ? 'sample'
                      : 'live',
                  quick: state.uri.queryParameters['entry'] == 'quick',
                ),
              ),
            ),
            GoRoute(
              path: AppPaths.reports,
              pageBuilder: (context, state) => _fadeFromTopPage(
                context,
                state,
                const Entries(key: ValueKey('reports'), tasks: false),
              ),
            ),
            GoRoute(
              path: '${AppPaths.reports}/:id',
              pageBuilder: (context, state) => _fadeFromTopPage(
                context,
                state,
                Report(
                  key: ValueKey(state.pathParameters['id']),
                  id: state.pathParameters['id']!,
                ),
              ),
            ),
            GoRoute(
              path: AppPaths.followUps,
              pageBuilder: (context, state) => _fadeFromTopPage(
                context,
                state,
                const Entries(key: ValueKey('tasks'), tasks: true),
              ),
            ),
          ],
        ),
      ],
    );
  }

  @override
  void dispose() {
    router.dispose();
    api.client.close();
    prefs.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: prefs,
    builder: (context, _) => MaterialApp.router(
      title: 'AshaSathi',
      debugShowCheckedModeBanner: false,
      theme: notebookTheme(),
      routerConfig: router,
      locale: Locale(prefs.ui.split('-').first),
      localizationsDelegates: Strings.localizationsDelegates,
      supportedLocales: Strings.supportedLocales,
      builder: (context, child) => FutureBuilder<Json>(
        future: boot,
        builder: (context, s) {
          if (s.hasError) {
            return Scaffold(
              body: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 480),
                  child: Trouble(
                    s.error!,
                    retry: () => setState(() => boot = open()),
                  ),
                ),
              ),
            );
          }
          if (!s.hasData) {
            return const Scaffold(
              body: Center(child: CircularProgressIndicator()),
            );
          }
          return Notebook(
            api: api,
            preferences: prefs,
            capabilities: s.data!,
            child: child!,
          );
        },
      ),
    ),
  );
}
