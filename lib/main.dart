import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart';

import 'app/nutribov_app.dart';
import 'data/auth_repository.dart';
import 'features/auth/auth_view_model.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  const configuredUrl = String.fromEnvironment('RURAL_FACIL_API_URL');
  final host = !kIsWeb && defaultTargetPlatform == TargetPlatform.android
      ? '10.0.2.2' : '127.0.0.1';
  final baseUrl = configuredUrl.isEmpty ? 'http://$host:8000/api/v1' : configuredUrl;
  runApp(RuralFacilApp(auth: AuthViewModel(AuthRepository(baseUrl))));
}
