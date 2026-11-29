import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'design.dart';
import 'motion.dart';
import 'notebook.dart';
import 'preferences.dart';
import 'routes.dart';

class Shell extends StatefulWidget {
  const Shell({super.key, required this.child, required this.path});
  final Widget child;
  final String path;

  @override
  State<Shell> createState() => _ShellState();
}

class _ShellState extends State<Shell> {
  final ScrollController _scrollController = ScrollController();

  @override
  void didUpdateWidget(covariant Shell oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.path != widget.path) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted || !_scrollController.hasClients) return;
        if (MediaQuery.disableAnimationsOf(context)) {
          _scrollController.jumpTo(0);
        } else {
          _scrollController.animateTo(
            0,
            duration: const Duration(milliseconds: 260),
            curve: Curves.easeOutCubic,
          );
        }
      });
    }
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final t = context.t, book = Notebook.of(context);
    final wide = MediaQuery.sizeOf(context).width >= 1024;
    final routeKey = widget.path;
    final path = Uri.tryParse(routeKey)?.path ?? routeKey;
    final child = widget.child;
    final routes = [
      AppPaths.home,
      AppPaths.reports,
      AppPaths.followUps,
      AppPaths.settings,
    ];
    final labels = [t.home, t.reports, t.followups, t.settings];
    final icons = [
      Icons.home_rounded,
      Icons.menu_book_rounded,
      Icons.event_available_rounded,
      Icons.tune_rounded,
    ];
    final index = routes
        .indexWhere((r) => r == '/' ? path == '/' : path.startsWith(r))
        .clamp(0, 3);
    Widget mark() => InkWell(
      onTap: () => context.go(AppPaths.landing),
      borderRadius: BorderRadius.circular(8),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: Image.asset('assets/monogram.png', width: 36, height: 36),
          ),
          const SizedBox(width: 10),
          Text('AshaSathi', style: title(25)),
        ],
      ),
    );
    final header = Container(
      padding: EdgeInsets.symmetric(horizontal: wide ? 40 : 16, vertical: 10),
      decoration: const BoxDecoration(
        border: Border(bottom: BorderSide(color: AshaColors.hairline)),
      ),
      child: Wrap(
        alignment: WrapAlignment.spaceBetween,
        crossAxisAlignment: WrapCrossAlignment.center,
        spacing: 12,
        children: [
          wide ? Text(t.notebook, style: title(21)) : mark(),
          TextButton.icon(
            onPressed: () => context.go(AppPaths.settings),
            icon: const Icon(Icons.language, size: 18),
            label: Text(languages[book.preferences.ui]!),
          ),
        ],
      ),
    );
    final page = Column(
      children: [
        SizedBox(width: double.infinity, child: header),
        Expanded(
          child: SingleChildScrollView(
            controller: _scrollController,
            physics: const ClampingScrollPhysics(),
            padding: EdgeInsets.fromLTRB(
              wide ? 40 : 20,
              wide ? 32 : 24,
              wide ? 40 : 20,
              40,
            ),
            child: Align(
              alignment: Alignment.topCenter,
              child: EasedScrollBody(
                controller: _scrollController,
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 900),
                  child: child,
                ),
              ),
            ),
          ),
        ),
      ],
    );
    return Scaffold(
      body: SafeArea(
        child: Row(
          children: [
            if (wide)
              Container(
                width: 228,
                color: AshaColors.sand,
                padding: const EdgeInsets.fromLTRB(20, 28, 20, 20),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    mark(),
                    const SizedBox(height: 44),
                    for (var i = 0; i < routes.length; i++)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 6),
                        child: ListTile(
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(10),
                          ),
                          selected: index == i,
                          selectedTileColor: AshaColors.bg,
                          selectedColor: AshaColors.ink,
                          leading: MotionIcon(icons[i], selected: index == i),
                          title: Text(labels[i]),
                          onTap: () => context.go(routes[i]),
                        ),
                      ),
                    const Spacer(),
                    const Divider(),
                    Text(t.welcome, style: title(20)),
                    Text(t.fiction, style: small),
                  ],
                ),
              ),
            Expanded(child: page),
          ],
        ),
      ),
      bottomNavigationBar: wide
          ? null
          : NavigationBar(
              selectedIndex: index,
              onDestinationSelected: (i) => context.go(routes[i]),
              backgroundColor: AshaColors.bg,
              indicatorColor: AshaColors.cream,
              destinations: [
                for (var i = 0; i < 4; i++)
                  NavigationDestination(
                    icon: MotionIcon(icons[i]),
                    selectedIcon: MotionIcon(icons[i], selected: true),
                    label: labels[i],
                  ),
              ],
            ),
    );
  }
}
