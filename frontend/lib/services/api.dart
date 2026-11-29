import 'dart:convert';
import 'dart:typed_data';
import 'package:http/http.dart' as http;

typedef Json = Map<String, dynamic>;

class ApiError implements Exception {
  final String message;
  final int status;
  ApiError(this.message, this.status);
  @override
  String toString() => message;
}

class Api {
  final http.Client client;
  Api({http.Client? client}) : client = client ?? http.Client();
  Uri uri(String path) => Uri.base.resolve('/api/v1$path');
  void check(http.Response r) {
    if (r.statusCode < 400) return;
    String message = 'Notebook request failed (HTTP ${r.statusCode}).';
    try {
      message =
          (jsonDecode(utf8.decode(r.bodyBytes)) as Json)['message'] ?? message;
    } on FormatException {
      /* Non-JSON proxy error */
    }
    throw ApiError(message, r.statusCode);
  }

  dynamic decode(http.Response r) {
    check(r);
    return jsonDecode(utf8.decode(r.bodyBytes));
  }

  Future<dynamic> get(String path) async =>
      decode(await client.get(uri(path)).timeout(const Duration(seconds: 90)));
  Future<Json> post(String path, [Json? body]) async =>
      decode(
            await client
                .post(
                  uri(path),
                  headers: {'Content-Type': 'application/json'},
                  body: jsonEncode(body ?? {}),
                )
                .timeout(const Duration(seconds: 90)),
          )
          as Json;
  Future<void> open() async {
    try {
      await get('/dashboard');
    } on ApiError catch (e) {
      if (e.status != 401) rethrow;
      await post('/demo/session');
    }
  }

  Future<({String text, String locale})> transcribe(
    Uint8List audio,
    String locale,
  ) async {
    final request = http.MultipartRequest('POST', uri('/speech/transcribe'))
      ..fields['locale'] = locale
      ..files.add(
        http.MultipartFile.fromBytes(
          'file',
          audio,
          filename: 'turn.wav',
          contentType: http.MediaType('audio', 'wav'),
        ),
      );
    final r = await http.Response.fromStream(
      await client.send(request).timeout(const Duration(seconds: 45)),
    );
    final result = decode(r);
    return (text: result['text'] as String, locale: result['locale'] as String);
  }

  Future<Uint8List> speech(String text, String locale) async {
    final r = await client
        .post(
          uri('/speech/synthesize'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'text': text, 'locale': locale}),
        )
        .timeout(const Duration(seconds: 45));
    check(r);
    return r.bodyBytes;
  }
}
