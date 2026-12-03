import 'package:flutter/material.dart';

import '../../core/design_system/widgets.dart';
import '../../core/design_system/brand.dart';
import 'auth_view_model.dart';

class AuthView extends StatefulWidget {
  const AuthView({super.key, required this.model});
  final AuthViewModel model;

  @override
  State<AuthView> createState() => _AuthViewState();
}

class _AuthViewState extends State<AuthView> {
  final _form = GlobalKey<FormState>();
  final _username = TextEditingController();
  final _password = TextEditingController();
  final _confirmation = TextEditingController();
  bool _register = false;
  bool _obscure = true;

  @override
  void dispose() {
    _username.dispose();
    _password.dispose();
    _confirmation.dispose();
    super.dispose();
  }

  void _submit() {
    if (_form.currentState!.validate()) {
      FocusScope.of(context).unfocus();
      widget.model.submit(_username.text.trim(), _password.text, register: _register);
    }
  }

  @override
  Widget build(BuildContext context) {
    final model = widget.model;
    return Scaffold(
      appBar: AppBar(title: const Text(ruralFacilName)),
      body: FarmPage(children: [
        const Align(alignment: Alignment.centerLeft, child: RuralFacilMark(size: 64)),
        PageHeading(_register ? 'Crie sua conta' : 'Entre na sua conta',
            'Consultoria Pecuária'),
        Form(
          key: _form,
          child: AutofillGroup(child: FarmPanel(children: [
            TextFormField(
              controller: _username,
              enabled: !model.busy,
              autofillHints: const [AutofillHints.username],
              decoration: const InputDecoration(labelText: 'Usuário'),
              validator: (value) => RegExp(r'^[a-zA-Z0-9_.-]{3,40}$')
                      .hasMatch(value?.trim() ?? '')
                  ? null : 'Use de 3 a 40 letras, números, pontos, hífens ou _.', 
            ),
            TextFormField(
              controller: _password,
              enabled: !model.busy,
              obscureText: _obscure,
              autofillHints: [_register ? AutofillHints.newPassword : AutofillHints.password],
              decoration: InputDecoration(labelText: 'Senha', suffixIcon: IconButton(
                tooltip: _obscure ? 'Mostrar senha' : 'Ocultar senha',
                icon: Icon(_obscure ? Icons.visibility_outlined : Icons.visibility_off_outlined),
                onPressed: () => setState(() => _obscure = !_obscure),
              )),
              validator: (value) => (value ?? '').runes.length < 8 ||
                      (value ?? '').runes.length > 128 ? 'Use de 8 a 128 caracteres.' : null,
            ),
            if (_register)
              TextFormField(
                controller: _confirmation,
                enabled: !model.busy,
                obscureText: _obscure,
                decoration: const InputDecoration(labelText: 'Confirme a senha'),
                validator: (value) => value == _password.text ? null : 'As senhas devem ser iguais.',
              ),
            if (model.error case final error?) FarmNotice(error, error: true),
            FilledButton(
              onPressed: model.busy ? null : _submit,
              child: Text(model.busy ? 'Aguarde…' : (_register ? 'Cadastrar' : 'Entrar')),
            ),
            TextButton(
              onPressed: model.busy ? null : () {
                _password.clear();
                _confirmation.clear();
                _form.currentState?.reset();
                setState(() {
                  _register = !_register;
                  _obscure = true;
                });
                model.clearError();
              },
              child: Text(_register ? 'Já tenho conta' : 'Criar conta'),
            ),
          ])),
        ),
      ]),
    );
  }
}
