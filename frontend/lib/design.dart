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
TextStyle title(double size, {Color color = AshaColors.ink}) => TextStyle(
  fontFamily: 'Playfair Display',
  fontFamilyFallback: fallbacks,
  fontSize: size,
  height: 1.2,
  letterSpacing: -0.015 * size,
  color: color,
);
const mono = TextStyle(
  fontFamily: 'JetBrains Mono',
  fontSize: 13,
  color: AshaColors.muted,
);
const small = TextStyle(fontSize: 14, color: AshaColors.muted, height: 1.5);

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
    fontFamily: 'Inter',
    fontFamilyFallback: fallbacks,
    colorScheme: scheme,
    scaffoldBackgroundColor: AshaColors.bg,
    dividerColor: AshaColors.hairline,
    textTheme: const TextTheme(
      bodyMedium: TextStyle(fontSize: 16, height: 1.5),
      bodyLarge: TextStyle(fontSize: 17, height: 1.5),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        minimumSize: const Size(48, 48),
        shape: shape,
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
    ),
  );
}
