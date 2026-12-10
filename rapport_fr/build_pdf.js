// Génère rapport_fr.pdf : numéros de page en bas à droite (sauf couverture et table des matières),
// table des matières mise à jour selon la mise en page réelle.
const {chromium} = require('playwright');
const {execFileSync} = require('child_process');
const fs = require('fs');
const footer = `<div style="width:100%;font-family:'Liberation Serif',serif;font-size:12pt;text-align:right;padding:0 25mm 9mm 0;"><span class="pageNumber"></span></div>`;
async function render(page, path, withFooter) {
  await page.pdf({path, format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: withFooter, headerTemplate: '<div></div>', footerTemplate: withFooter ? footer : '<div></div>'});
}
(async () => {
  const b = await chromium.launch(); const page = await b.newPage();
  await page.goto('file://' + process.cwd() + '/rapport_fr.html'); await page.waitForTimeout(500);
  await render(page, 'tmp_full.pdf', true);
  const n = parseInt(execFileSync('pdfinfo', ['tmp_full.pdf']).toString().match(/Pages:\s+(\d+)/)[1]);
  const pages = [];
  for (let i = 1; i <= n; i++) pages.push(execFileSync('pdftotext', ['-f', String(i), '-l', String(i), 'tmp_full.pdf', '-']).toString());
  const marks = {s1: '1.Introduction', s2: "2.Lesjoueursetl'ordre", s3: '3.Lesissuespossibles', s4: "4.L'impactdesfrais",
    s5: '5.Quandlesdocuments', s6: '6.Leséquilibresdujeu', s7: '7.Conclusion', s8: '8.Références', s9: '9.Annexes',
    a: 'AnnexeA:Arbredujeu', b: 'AnnexeB:Valeurs', c: 'AnnexeC:Calcul', d: 'AnnexeD:Calcul', e: 'AnnexeE:Cas', f: 'AnnexeF:Calcul'};
  const found = {};
  for (const [k, key] of Object.entries(marks)) {
    for (let i = 2; i < n; i++) {
      if (pages[i].replace(/\s/g, '').replace(/’/g, "'").includes(key)) { found[k] = i + 1; break; }
    }
  }
  console.log(JSON.stringify(found), 'pages:', n);
  await page.evaluate(f => {
    for (const [k, v] of Object.entries(f)) { const e = document.querySelector(`[data-toc="${k}"]`); if (e) e.textContent = v; }
  }, found);
  await render(page, 'tmp_full.pdf', true);
  await render(page, 'tmp_nofoot.pdf', false);
  await b.close();
  execFileSync('pdfseparate', ['-f', '1', '-l', '2', 'tmp_nofoot.pdf', 'tmp_p%d.pdf']);
  execFileSync('pdfseparate', ['-f', '3', '-l', String(n), 'tmp_full.pdf', 'tmp_q%d.pdf']);
  const parts = ['tmp_p1.pdf', 'tmp_p2.pdf'];
  for (let i = 3; i <= n; i++) parts.push(`tmp_q${i}.pdf`);
  execFileSync('pdfunite', [...parts, 'rapport_fr.pdf']);
  for (const f of fs.readdirSync('.')) if (f.startsWith('tmp_')) fs.unlinkSync(f);
})();
