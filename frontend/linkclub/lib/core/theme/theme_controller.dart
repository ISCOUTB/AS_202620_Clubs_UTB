import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

class ThemeController {
  ThemeController._();

  static final ValueNotifier<ThemeMode> mode = ValueNotifier(ThemeMode.system);
  static const _prefsKey = 'theme_mode';
  static SharedPreferences? _prefs;

  static Future<void> init() async {
    _prefs ??= await SharedPreferences.getInstance();
    final saved = _prefs!.getString(_prefsKey);
    mode.value = ThemeMode.values.firstWhere(
      (e) => e.name == saved,
      orElse: () => ThemeMode.system,
    );
  }

  /// Determina si la interfaz se está renderizando en oscuro,
  /// incluso cuando el modo activo es ThemeMode.system.
  static bool get isDark {
    if (mode.value == ThemeMode.system) {
      return WidgetsBinding.instance.platformDispatcher.platformBrightness ==
          Brightness.dark;
    }
    return mode.value == ThemeMode.dark;
  }

  static Future<void> toggle() async {
    final newMode = isDark ? ThemeMode.light : ThemeMode.dark;
    mode.value = newMode;

    final prefs = _prefs ??= await SharedPreferences.getInstance();
    await prefs.setString(_prefsKey, newMode.name);
  }
}
