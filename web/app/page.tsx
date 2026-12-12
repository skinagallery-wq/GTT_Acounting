const features = [
  ["Double-entry core", "Balanced journal entries, a structured chart of accounts and traceable financial records."],
  ["Invoices & expenses", "Create sales documents, track purchases and keep supporting records together."],
  ["Multi-company workspace", "Organize companies, branches, teams and role-based access in one workspace."],
  ["Multi-currency ready", "Record currency codes and dated exchange rates with clear conversion history."],
  ["Management reports", "Understand cash flow, receivables, payables and business performance."],
  ["Bilingual experience", "Designed for Persian RTL and English LTR interfaces."],
];

export default function Home() {
  return (
    <main>
      <nav className="nav wrap">
        <a className="brand" href="#" aria-label="GTT Accounting home"><span>GTT</span> ACCOUNTING</a>
        <a className="nav-link" href="#features">Platform</a>
      </nav>
      <section className="hero wrap">
        <div className="eyebrow"><i /> BUSINESS FINANCE, MADE CLEAR</div>
        <h1>Know your numbers.<br /><em>Lead with confidence.</em></h1>
        <p className="lead">A modern accounting platform for companies that need clarity across invoices, expenses, cash flow and financial reporting — in Iran and beyond.</p>
        <div className="actions">
          <a className="primary" href="#features">Explore the platform <span>↗</span></a>
          <a className="secondary" href="mailto:hello@gttaccounting.com">Business enquiries</a>
        </div>
        <div className="dashboard" aria-label="Illustrative finance dashboard preview">
          <div className="dash-top"><div><b>Financial overview</b><small>Illustrative interface preview · sample data</small></div><span className="period">This quarter⌄</span></div>
          <div className="metrics">
            <div><small>REVENUE</small><strong>€48,290</strong><label>Sample figure</label></div>
            <div><small>EXPENSES</small><strong>€19,640</strong><label>Sample figure</label></div>
            <div><small>NET RESULT</small><strong>€28,650</strong><label>Sample figure</label></div>
          </div>
          <div className="chart" aria-hidden="true"><div className="chart-label">Cash flow overview <span>Jan — Jun</span></div><div className="bars">{[38,55,44,72,61,88,68,96,75,84,66,100].map((h,i)=><i key={i} style={{height: h+"%"}} />)}</div></div>
          <div className="dash-foot"><span><i className="dot teal" /> Income</span><span><i className="dot gold" /> Expenses</span><span className="sample">DEMO VISUAL · NOT LIVE FINANCIAL DATA</span></div>
        </div>
        <p className="note">Product preview only. Figures shown are illustrative and do not represent real company accounts.</p>
      </section>
      <section className="features wrap" id="features">
        <div className="section-head"><div className="eyebrow">ONE CONNECTED WORKSPACE</div><h2>Financial control,<br /><em>without the complexity.</em></h2></div>
        <div className="feature-grid">{features.map(([title,desc],i)=><article className="feature" key={title}><span className="number">0{i+1}</span><h3>{title}</h3><p>{desc}</p></article>)}</div>
      </section>
      <section className="closing wrap"><div><div className="eyebrow">BUILT FOR GROWING BUSINESSES</div><h2>From daily transactions<br />to better decisions.</h2><p>GTT Accounting is being developed with a shared accounting core and country-specific localization.</p></div><a className="primary" href="mailto:hello@gttaccounting.com">Contact the team ↗</a></section>
      <footer className="footer wrap"><a className="brand" href="#"><span>GTT</span> ACCOUNTING</a><p>© {new Date().getFullYear()} GTT Accounting. All rights reserved.</p><small>Development preview. Features and integrations are subject to implementation and verification.</small></footer>
    </main>
  );
}
