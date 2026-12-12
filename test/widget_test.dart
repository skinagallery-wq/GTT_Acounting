import 'package:flutter_test/flutter_test.dart';
import 'package:gtt_accounting/main.dart';

void main() {
  testWidgets('Ledgerly dashboard renders', (tester) async {
    await tester.pumpWidget(const LedgerlyApp());
    await tester.pumpAndSettle();
    expect(find.text('Ledgerly'), findsOneWidget);
    expect(find.text('TOTAL BALANCE'), findsOneWidget);
    expect(find.text('Recent activity'), findsOneWidget);
  });
}
