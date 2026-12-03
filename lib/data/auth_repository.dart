import 'dart:convert';

import 'package:http/http.dart' as http;

class Account {
  const Account(this.id, this.username);
  final String id;
  final String username;
}

class AuthRepository {
  const AuthRepository(this.baseUrl);
  final String baseUrl;

  Future<Account> authenticate(String username, String password,
      {required bool register}) async {
    final operation = register ? 'cadastro' : 'login';
    final response = await http.post(
      Uri.parse('$baseUrl/auth/$operation'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'usuario': username, 'senha': password}),
    ).timeout(const Duration(seconds: 15));
    if (response.statusCode == 401) {
      throw const FormatException('Usuário ou senha inválidos.');
    }
    if (response.statusCode == 409) {
      throw const FormatException('Esse usuário já está cadastrado.');
    }
    if (response.statusCode == 422) {
      throw const FormatException('Confira o usuário e a senha informados.');
    }
    if (response.statusCode != (register ? 201 : 200)) {
      throw const FormatException('O servidor não conseguiu processar a solicitação.');
    }
    final data = jsonDecode(utf8.decode(response.bodyBytes)) as Map<String, dynamic>;
    return Account(data['id'] as String, data['usuario'] as String);
  }
}
