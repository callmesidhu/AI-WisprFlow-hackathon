import 'package:flutter/material.dart';
import 'package:flutter_web_plugins/url_strategy.dart';
import 'package:go_router/go_router.dart';
import 'components.dart';
import 'conversation.dart';
import 'design.dart';
import 'home.dart';
import 'l10n/strings.dart';
import 'lists.dart';
import 'notebook.dart';
import 'preferences.dart';
import 'report.dart';
import 'services/api.dart';
import 'settings.dart';
import 'shell.dart';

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
      routes: [
        ShellRoute(
          builder: (c, s, child) => Shell(path: s.uri.path, child: child),
          routes: [
            GoRoute(path: '/', builder: (c, s) => const Home()),
            GoRoute(path: '/settings', builder: (c, s) => const Settings()),
            GoRoute(
              path: '/quick-report',
              builder: (c, s) => const Conversation(
                key: ValueKey('quick'),
                id: 'new',
                quick: true,
              ),
            ),
            GoRoute(
              path: '/conversation/:id',
              builder: (c, s) => Conversation(
                key: ValueKey(s.uri.toString()),
                id: s.pathParameters['id']!,
                mode: s.uri.queryParameters['mode'] == 'sample'
                    ? 'sample'
                    : 'live',
                quick: s.uri.queryParameters['entry'] == 'quick',
              ),
            ),
            GoRoute(
              path: '/reports',
              builder: (c, s) =>
                  const Entries(key: ValueKey('reports'), tasks: false),
            ),
            GoRoute(
              path: '/reports/:id',
              builder: (c, s) => Report(
                key: ValueKey(s.pathParameters['id']),
                id: s.pathParameters['id']!,
              ),
            ),
            GoRoute(
              path: '/follow-ups',
              builder: (c, s) =>
                  const Entries(key: ValueKey('tasks'), tasks: true),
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
