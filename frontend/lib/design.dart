import 'package:flutter/material.dart';
import 'l10n/strings.dart';

abstract final class AshaColors {
  static const bg = Color(0xFFFAF7F2),
      sand = Color(0xFFD9CFBA),
      cream = Color(0xFFEDE6D6),
      ink = Color(0xFF0B0B0B),
      muted = Color(0xFF5C5247),
      hairline = Color(0xFFCFC5B2),
      borderSubtle = Color(0x2E3A342C),
      white = Color(0xFFFFFFFF),
      confirmed = Color(0xFF5E7153),
      confirmedBg = Color(0x1F5E7153),
      pending = Color(0xFFB5835A),
      pendingBg = Color(0x1FB5835A),
      overdue = Color(0xFF9E4738),
      overdueBg = Color(0x1F9E4738),
      draft = Color(0xFF4A4036),
      draftBg = Color(0x1F4A4036);
}

const fallbacks = ['Noto Sans Malayalam', 'Noto Sans Devanagari'];

@immutable
class NotebookStatus extends ThemeExtension<NotebookStatus> {
  const NotebookStatus({
    this.confirmed = AshaColors.confirmedBg,
    this.pending = AshaColors.pendingBg,
  });
  final Color confirmed, pending;
  @override
  NotebookStatus copyWith({Color? confirmed, Color? pending}) => NotebookStatus(
    confirmed: confirmed ?? this.confirmed,
    pending: pending ?? this.pending,
  );
  @override
  NotebookStatus lerp(NotebookStatus? other, double t) => other == null
      ? this
      : NotebookStatus(
          confirmed: Color.lerp(confirmed, other.confirmed, t)!,
          pending: Color.lerp(pending, other.pending, t)!,
        );
}

TextStyle title(double size, {Color color = AshaColors.ink}) => TextStyle(
  // A heavier sans heading is easier to scan on small screens than the former
  // thin display serif, while the warm palette keeps the editorial feel.
  fontFamily: 'Inter',
  fontFamilyFallback: fallbacks,
  fontSize: size,
  fontWeight: FontWeight.w700,
  height: 1.18,
  letterSpacing: -0.02 * size,
  color: color,
);
const mono = TextStyle(
  fontFamily: 'JetBrains Mono',
  fontSize: 14,
  fontWeight: FontWeight.w600,
  color: AshaColors.muted,
);
const small = TextStyle(
  fontSize: 15,
  fontWeight: FontWeight.w500,
  color: AshaColors.muted,
  height: 1.55,
);

extension Copy on BuildContext {
  Strings get t => Strings.of(this);
}

ThemeData notebookTheme() {
  const scheme = ColorScheme.light(
    primary: AshaColors.ink,
    onPrimary: AshaColors.white,
    secondary: AshaColors.confirmed,
    surface: AshaColors.bg,
    onSurface: AshaColors.ink,
    error: AshaColors.overdue,
    outline: AshaColors.hairline,
    primaryContainer: AshaColors.cream,
    secondaryContainer: AshaColors.cream,
  );
  final shape = RoundedRectangleBorder(borderRadius: BorderRadius.circular(12));
  return ThemeData(
    useMaterial3: true,
    extensions: const [NotebookStatus()],
    fontFamily: 'Inter',
    fontFamilyFallback: fallbacks,
    colorScheme: scheme,
    scaffoldBackgroundColor: AshaColors.bg,
    dividerColor: AshaColors.hairline,
    textTheme: const TextTheme(
      bodySmall: TextStyle(
        fontSize: 15,
        fontWeight: FontWeight.w500,
        height: 1.55,
      ),
      bodyMedium: TextStyle(
        fontSize: 17,
        fontWeight: FontWeight.w500,
        height: 1.55,
      ),
      bodyLarge: TextStyle(
        fontSize: 18,
        fontWeight: FontWeight.w500,
        height: 1.55,
      ),
      titleMedium: TextStyle(fontSize: 17, fontWeight: FontWeight.w600),
      labelSmall: TextStyle(fontSize: 14, fontWeight: FontWeight.w600),
      labelMedium: TextStyle(fontSize: 15, fontWeight: FontWeight.w600),
      labelLarge: TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
    ),
    listTileTheme: const ListTileThemeData(
      titleTextStyle: TextStyle(
        fontSize: 17,
        fontWeight: FontWeight.w600,
        color: AshaColors.ink,
      ),
      subtitleTextStyle: TextStyle(
        fontSize: 15,
        fontWeight: FontWeight.w500,
        height: 1.5,
        color: AshaColors.muted,
      ),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(
        minimumSize: const Size(48, 48),
        textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
      ),
    ),
    navigationBarTheme: const NavigationBarThemeData(
      labelTextStyle: WidgetStatePropertyAll(
        TextStyle(fontSize: 14, fontWeight: FontWeight.w600),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        minimumSize: const Size(48, 48),
        shape: shape,
        textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        minimumSize: const Size(48, 48),
        foregroundColor: AshaColors.ink,
        side: const BorderSide(color: AshaColors.hairline),
        shape: shape,
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: AshaColors.white,
      border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: AshaColors.hairline),
      ),
      labelStyle: const TextStyle(
        fontSize: 16,
        fontWeight: FontWeight.w500,
        color: AshaColors.muted,
      ),
      hintStyle: const TextStyle(fontSize: 16, color: AshaColors.muted),
    ),
  );
}
