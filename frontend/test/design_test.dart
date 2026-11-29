import 'package:ashasathi/design.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('notebook text remains legible on paper and primary controls', () {
    double contrast(Color a, Color b) {
      final levels = [a.computeLuminance(), b.computeLuminance()]..sort();
      return (levels.last + 0.05) / (levels.first + 0.05);
    }

    expect(
      contrast(AshaColors.muted, AshaColors.bg),
      greaterThanOrEqualTo(4.5),
    );
    expect(
      contrast(AshaColors.white, AshaColors.ink),
      greaterThanOrEqualTo(4.5),
    );
    expect(
      contrast(AshaColors.ink, AshaColors.cream),
      greaterThanOrEqualTo(4.5),
    );
  });
}
