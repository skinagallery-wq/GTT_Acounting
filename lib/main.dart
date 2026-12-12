// Ledgerly local transaction persistence.
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() => runApp(const LedgerlyApp());

const navy = Color(0xFF142B45);
const teal = Color(0xFF167D91);
const green = Color(0xFF35A78B);
const canvas = Color(0xFFF2F5F7);
const coral = Color(0xFFD47B68);

class LedgerlyApp extends StatelessWidget {
  const LedgerlyApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
    debugShowCheckedModeBanner: false,
    title: 'Ledgerly Business Accounting',
    theme: ThemeData(useMaterial3: true, scaffoldBackgroundColor: canvas,
      colorScheme: ColorScheme.fromSeed(seedColor: teal),
      appBarTheme: const AppBarTheme(backgroundColor: canvas, foregroundColor: navy, elevation: 0)),
    home: const HomePage(),
  );
}

class Tx {
  Tx(this.title, this.category, this.amount, this.income);
  final String title, category;
  final double amount;
  final bool income;

  Map<String, dynamic> toJson() => {'title': title, 'category': category, 'amount': amount, 'income': income};

  factory Tx.fromJson(Map<String, dynamic> json) => Tx(
    json['title'] as String,
    (json['category'] as String?) ?? 'General',
    (json['amount'] as num).toDouble(),
    json['income'] as bool,
  );
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});
  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  int tab = 0;
  List<Tx> items = [];
  bool loading = true;
  static const storageKey = 'ledgerly_transactions_v1';

  @override
  void initState() {
    super.initState();
    _loadTransactions();
  }

  Future<void> _loadTransactions() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final raw = prefs.getString(storageKey);
      final data = raw == null ? <dynamic>[] : jsonDecode(raw) as List<dynamic>;
      final loaded = data.map((e) => Tx.fromJson(Map<String, dynamic>.from(e as Map))).toList();
      if (!mounted) return;
      setState(() { items = loaded; loading = false; });
    } catch (_) {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<bool> _persistTransactions(List<Tx> next) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final ok = await prefs.setString(storageKey, jsonEncode(next.map((e) => e.toJson()).toList()));
      if (ok && mounted) setState(() => items = next);
      return ok;
    } catch (_) { return false; }
  }
  double get income => items.where((e) => e.income).fold(0, (a, e) => a + e.amount);
  double get expense => items.where((e) => !e.income).fold(0, (a, e) => a + e.amount);
  String cash(double n) => '\$' + n.toStringAsFixed(2);

  @override
  Widget build(BuildContext context) {
    final pages = [_dashboard(), _transactions(), _reports(), _settings()];
    return Scaffold(
      appBar: AppBar(title: const Row(children: [
        Icon(Icons.account_balance_wallet_rounded, color: teal, size: 25),
        SizedBox(width: 9),
        Text('Ledgerly', style: TextStyle(fontWeight: FontWeight.w800, letterSpacing: -.5)),
      ]), actions: [IconButton(onPressed: _add, icon: const Icon(Icons.add_circle_outline, color: teal)), const SizedBox(width: 8)]),
      body: SafeArea(child: loading ? const Center(child: CircularProgressIndicator()) : AnimatedSwitcher(duration: const Duration(milliseconds: 200), child: pages[tab])),
      floatingActionButton: tab < 2 ? FloatingActionButton.extended(
        onPressed: _add, backgroundColor: navy, foregroundColor: Colors.white,
        icon: const Icon(Icons.add), label: const Text('New entry')) : null,
      bottomNavigationBar: NavigationBar(selectedIndex: tab, onDestinationSelected: (v) => setState(() => tab = v),
        backgroundColor: Colors.white, indicatorColor: teal.withValues(alpha: .12),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.grid_view_rounded), label: 'Overview'),
          NavigationDestination(icon: Icon(Icons.receipt_long_rounded), label: 'Entries'),
          NavigationDestination(icon: Icon(Icons.bar_chart_rounded), label: 'Reports'),
          NavigationDestination(icon: Icon(Icons.tune_rounded), label: 'Settings'),
        ]),
    );
  }

  Widget _dashboard() => ListView(key: const ValueKey('home'), padding: const EdgeInsets.fromLTRB(18, 8, 18, 100), children: [
    Container(padding: const EdgeInsets.all(22), decoration: BoxDecoration(
      gradient: const LinearGradient(colors: [navy, Color(0xFF24516A)], begin: Alignment.topLeft, end: Alignment.bottomRight),
      borderRadius: BorderRadius.circular(24), boxShadow: [BoxShadow(color: navy.withValues(alpha: .15), blurRadius: 20, offset: const Offset(0, 9))]),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Text('TOTAL BALANCE', style: TextStyle(color: Colors.white70, fontSize: 11, letterSpacing: 1.5, fontWeight: FontWeight.w700)),
        const SizedBox(height: 10),
        Text(cash(income - expense), style: const TextStyle(color: Colors.white, fontSize: 34, fontWeight: FontWeight.w800, letterSpacing: -1)),
        const SizedBox(height: 18),
        const Row(children: [Icon(Icons.trending_up, color: Color(0xFF8CE0C1), size: 18), SizedBox(width: 6),
          Text('Your business at a glance', style: TextStyle(color: Colors.white70, fontSize: 12)), Spacer(),
          Icon(Icons.shield_outlined, color: Color(0xFFD9A85B), size: 18)]),
      ])),
    const SizedBox(height: 20),
    Row(children: [Expanded(child: _metric('Income', cash(income), Icons.south_west_rounded, green)),
      const SizedBox(width: 12), Expanded(child: _metric('Expenses', cash(expense), Icons.north_east_rounded, coral))]),
    const SizedBox(height: 24),
    Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
      const Text('Recent activity', style: TextStyle(fontSize: 18, color: navy, fontWeight: FontWeight.w800)),
      TextButton(onPressed: () => setState(() => tab = 1), child: const Text('View all'))]),
    if (items.isEmpty) const Padding(padding: EdgeInsets.all(20), child: Text('No transactions yet. Tap New entry to add one.', textAlign: TextAlign.center, style: TextStyle(color: Colors.black54))) else ...items.take(4).map(_tile),
    const SizedBox(height: 16),
    Container(padding: const EdgeInsets.all(15), decoration: BoxDecoration(color: const Color(0xFFFFF7E9), borderRadius: BorderRadius.circular(17)),
      child: const Row(children: [Icon(Icons.lightbulb_outline, color: Color(0xFF9A6B25)), SizedBox(width: 10),
        Expanded(child: Text('Record every transaction to keep your books up to date.', style: TextStyle(color: Color(0xFF765523), fontSize: 12)))])),
    const SizedBox(height: 14),
    const Center(child: Text('DEMO BUILD • Sample data stored on this device only', style: TextStyle(fontSize: 10, color: Colors.black45))),
  ]);

  Widget _metric(String label, String value, IconData icon, Color color) => Container(
    padding: const EdgeInsets.all(15), decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(18)),
    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Row(children: [Icon(icon, color: color, size: 18), const SizedBox(width: 7), Text(label, style: const TextStyle(color: Colors.black54, fontSize: 12))]),
      const SizedBox(height: 12), FittedBox(child: Text(value, style: const TextStyle(color: navy, fontSize: 21, fontWeight: FontWeight.w800))),
    ]));

  Widget _transactions() => ListView(key: const ValueKey('entries'), padding: const EdgeInsets.fromLTRB(18, 14, 18, 100), children: [
    const Text('Transactions', style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800, color: navy)),
    const SizedBox(height: 5), const Text('Track money moving in and out of your business.', style: TextStyle(color: Colors.black54)),
    const SizedBox(height: 18), if (items.isEmpty) const Text('No transactions recorded yet.', style: TextStyle(color: Colors.black54)) else ...items.map(_tile),
  ]);

  Widget _tile(Tx e) => Container(margin: const EdgeInsets.only(bottom: 10), padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 13),
    decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(16)),
    child: Row(children: [
      Container(width: 42, height: 42, decoration: BoxDecoration(color: (e.income ? green : coral).withValues(alpha: .12), borderRadius: BorderRadius.circular(13)),
        child: Icon(e.income ? Icons.south_west_rounded : Icons.north_east_rounded, color: e.income ? green : coral)),
      const SizedBox(width: 12),
      Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(e.title, style: const TextStyle(color: navy, fontWeight: FontWeight.w700)),
        const SizedBox(height: 3), Text(e.category, style: const TextStyle(color: Colors.black45, fontSize: 11))])),
      Text((e.income ? '+' : '-') + cash(e.amount), style: TextStyle(color: e.income ? green : coral, fontWeight: FontWeight.w800)),
    ]));

  Widget _reports() => ListView(key: const ValueKey('reports'), padding: const EdgeInsets.all(20), children: [
    const Text('Financial reports', style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800, color: navy)),
    const SizedBox(height: 8), const Text('A summary based on the entries in this demo.', style: TextStyle(color: Colors.black54)),
    const SizedBox(height: 22), _reportLine('Total income', cash(income), green),
    _reportLine('Total expenses', cash(expense), coral), _reportLine('Net movement', cash(income - expense), teal),
    const SizedBox(height: 15), const Text('Export, tax reports and accounting statements require the secure accounting backend.', style: TextStyle(color: Colors.black54, height: 1.5)),
  ]);

  Widget _reportLine(String label, String value, Color color) => Container(margin: const EdgeInsets.only(bottom: 12), padding: const EdgeInsets.all(18),
    decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(16)),
    child: Row(children: [Container(width: 4, height: 34, decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(4))),
      const SizedBox(width: 12), Expanded(child: Text(label, style: const TextStyle(color: navy, fontWeight: FontWeight.w600))),
      Text(value, style: const TextStyle(color: navy, fontWeight: FontWeight.w800))]));

  Widget _settings() => ListView(key: const ValueKey('settings'), padding: const EdgeInsets.all(20), children: [
    const Text('Settings', style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800, color: navy)),
    const SizedBox(height: 18),
    _setting(Icons.business_outlined, 'Business profile', 'Company details and preferences'),
    _setting(Icons.language_rounded, 'Language', 'English • initial build'),
    _setting(Icons.currency_exchange_rounded, 'Base currency', 'USD • demo'),
    _setting(Icons.lock_outline_rounded, 'Security', 'Sign-in and access controls'),
    _setting(Icons.cloud_sync_outlined, 'Data & backup', 'Cloud sync is not connected'),
    const SizedBox(height: 18),
    const Text('This early build uses local demo data. Do not enter real customer, banking or confidential financial information.', style: TextStyle(color: Colors.black54, height: 1.5)),
  ]);

  Widget _setting(IconData icon, String title, String subtitle) => ListTile(
    contentPadding: const EdgeInsets.symmetric(vertical: 5),
    leading: CircleAvatar(backgroundColor: teal.withValues(alpha: .1), child: Icon(icon, color: teal)),
    title: Text(title, style: const TextStyle(color: navy, fontWeight: FontWeight.w700)),
    subtitle: Text(subtitle, style: const TextStyle(fontSize: 11)),
    trailing: const Icon(Icons.chevron_right, color: Colors.black38));

  Future<void> _add() async {
    final title = TextEditingController();
    final amount = TextEditingController();
    bool isIncome = true;
    final value = await showDialog<Tx>(context: context, builder: (context) =>
      StatefulBuilder(builder: (context, refresh) => AlertDialog(
        title: const Text('New transaction'),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
        content: Column(mainAxisSize: MainAxisSize.min, children: [
          TextField(controller: title, decoration: const InputDecoration(labelText: 'Description', border: OutlineInputBorder())),
          const SizedBox(height: 12),
          TextField(controller: amount, keyboardType: const TextInputType.numberWithOptions(decimal: true),
            decoration: const InputDecoration(labelText: 'Amount (USD)', border: OutlineInputBorder())),
          const SizedBox(height: 12),
          SegmentedButton<bool>(segments: const [
            ButtonSegment(value: true, label: Text('Income'), icon: Icon(Icons.add)),
            ButtonSegment(value: false, label: Text('Expense'), icon: Icon(Icons.remove))],
            selected: {isIncome}, onSelectionChanged: (v) => refresh(() => isIncome = v.first)),
        ]),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancel')),
          FilledButton(onPressed: () {
            final parsed = double.tryParse(amount.text.trim().replaceAll(',', '.'));
            if (title.text.trim().isEmpty || parsed == null || parsed <= 0) return;
            Navigator.pop(context, Tx(title.text.trim(), 'General', parsed, isIncome));
          }, child: const Text('Save entry')),
        ],
      )));
    title.dispose();
    amount.dispose();
    if (value != null && mounted) {
      final ok = await _persistTransactions([value, ...items]);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(ok ? 'Transaction saved on this device.' : 'Could not save transaction. Try again.')));
    }
  }
}
