import 'package:ashasathi/design.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('shared text styles use readable size and weight', () {
    expect(title(24).fontFamily, 'Inter');
    expect(title(24).fontWeight, FontWeight.w700);
    expect(small.fontSize, greaterThanOrEqualTo(15));
    expect(small.fontWeight, FontWeight.w500);
    expect(mono.fontSize, greaterThanOrEqualTo(14));

    final theme = notebookTheme();
    expect(theme.textTheme.bodyMedium!.fontSize, greaterThanOrEqualTo(17));
    expect(
      theme.textButtonTheme.style!.textStyle!.resolve({})!.fontSize,
      greaterThanOrEqualTo(16),
    );
  });
}
