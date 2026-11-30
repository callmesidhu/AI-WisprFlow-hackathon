abstract final class AppPaths {
  static const landing = '/';
  static const home = '/home';
  static const reports = '/reports';
  static const followUps = '/follow-ups';
  static const settings = '/settings';
  static const quickReport = '/quick-report';
  static const conversationNew = '/conversation/new';
  static const conversationPattern = '/conversation/:id';

  static String report(String id) => '$reports/$id';
  static String conversation(String id) => '/conversation/$id';
  static String get sampleConversation => '$conversationNew?mode=sample';
  static String get suggestedVisit => '$conversationNew?suggestion=visit';
}
