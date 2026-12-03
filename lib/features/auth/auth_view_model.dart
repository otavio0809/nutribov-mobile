import 'package:flutter/foundation.dart';

import '../../data/auth_repository.dart';

class AuthViewModel extends ChangeNotifier {
  AuthViewModel(this.repository);
  final AuthRepository repository;
  Account? _account;
  bool _busy = false;
  String? _error;

  Account? get account => _account;
  bool get busy => _busy;
  String? get error => _error;

  Future<void> submit(String username, String password, {required bool register}) async {
    if (_busy) return;
    _busy = true;
    _error = null;
    notifyListeners();
    try {
      _account = await repository.authenticate(username, password, register: register);
    } on FormatException catch (error) {
      _error = error.message;
    } on Exception {
      _error = 'Não foi possível conectar à API. Verifique a conexão e tente novamente.';
    } finally {
      _busy = false;
      notifyListeners();
    }
  }

  void clearError() {
    _error = null;
    notifyListeners();
  }

  void signOut() {
    _account = null;
    clearError();
  }
}
