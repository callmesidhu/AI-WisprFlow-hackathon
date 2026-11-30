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
import 'notebook_tabs.dart';
import 'preferences.dart';
import 'report.dart';
import 'routes.dart';
import 'services/api.dart';
import 'settings.dart';
import 'shell.dart';

Page<void> _notebookPage(GoRouterState state, Widget child) =>
    NoTransitionPage<void>(
      key: state.pageKey,
      child: NotebookPage(child: child),
    );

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
  int notebookGeneration = 0;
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
          pageBuilder: (context, state) => NoTransitionPage<void>(
            key: state.pageKey,
            child: const LandingPage(),
          ),
        ),
        StatefulShellRoute(
          navigatorContainerBuilder: (context, tabs, branches) =>
              NotebookTabs(index: tabs.currentIndex, branches: branches),
          pageBuilder: (context, state, tabs) => NoTransitionPage<void>(
            key: state.pageKey,
            child: Shell(
              path: state.uri.path,
              child: tabs,
              onTab: (index) => tabs.goBranch(
                index,
                initialLocation: index == tabs.currentIndex,
              ),
            ),
          ),
          branches: [
            StatefulShellBranch(
              routes: [
                GoRoute(
                  path: AppPaths.home,
                  pageBuilder: (context, state) =>
                      _notebookPage(state, const Home()),
                ),
              ],
            ),
            StatefulShellBranch(
              routes: [
                GoRoute(
                  path: AppPaths.reports,
                  pageBuilder: (context, state) =>
                      _notebookPage(state, const Entries(tasks: false)),
                  routes: [
                    GoRoute(
                      path: ':id',
                      pageBuilder: (context, state) => _notebookPage(
                        state,
                        Report(
                          key: ValueKey(state.pathParameters['id']),
                          id: state.pathParameters['id']!,
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
            StatefulShellBranch(
              routes: [
                GoRoute(
                  path: AppPaths.followUps,
                  pageBuilder: (context, state) =>
                      _notebookPage(state, const Entries(tasks: true)),
                ),
              ],
            ),
            StatefulShellBranch(
              routes: [
                GoRoute(
                  path: AppPaths.settings,
                  pageBuilder: (context, state) =>
                      _notebookPage(state, const Settings()),
                ),
              ],
            ),
          ],
        ),
        ShellRoute(
          pageBuilder: (context, state, child) => NoTransitionPage<void>(
            key: state.pageKey,
            child: Shell(path: state.uri.path, child: child),
          ),
          routes: [
            GoRoute(
              path: AppPaths.quickReport,
              pageBuilder: (context, state) => _notebookPage(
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
              pageBuilder: (context, state) => _notebookPage(
                state,
                Conversation(
                  key: ValueKey(state.uri.toString()),
                  id: state.pathParameters['id']!,
                  mode: state.uri.queryParameters['mode'] == 'sample'
                      ? 'sample'
                      : 'live',
                  quick: state.uri.queryParameters['entry'] == 'quick',
                  suggestedVisit:
                      state.uri.queryParameters['suggestion'] == 'visit',
                ),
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
            generation: notebookGeneration,
            onReset: () => setState(() => notebookGeneration++),
            child: child!,
          );
        },
      ),
    ),
  );
}
