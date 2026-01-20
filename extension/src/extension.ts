import * as vscode from 'vscode';
import axios from 'axios';

export function activate(context: vscode.ExtensionContext) {
  const diags = vscode.languages.createDiagnosticCollection('cpiDefects');
  const status = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 100);
  status.text = '$(pulse) Risk: --%';
  status.tooltip = 'CPI Defect Predictor (real-time ML risk analysis)';
  status.show();

  const cfg = () => vscode.workspace.getConfiguration();
  let debounceTimer: NodeJS.Timeout | null = null;

  const predict = async (doc: vscode.TextDocument) => {
    try {
      const text = doc.getText().trim();
      if (!text) {
        status.text = '$(dash) No code to analyze';
        diags.set(doc.uri, []);
        return;
      }

      const start = Date.now();
      const res = await axios.post('http://127.0.0.1:5010/predict', { text });
      const elapsed = Date.now() - start;

      const prob = res.data?.prob ?? 0;
      const riskPercent = Math.round(prob * 100);
      const threshold = cfg().get<number>('cpi.threshold', 0.65);

      const diagnostics: vscode.Diagnostic[] = [];
      if (prob >= threshold) {
        const range = new vscode.Range(0, 0, 0, 1);
        const d = new vscode.Diagnostic(
          range,
          `⚠️ High defect risk: ${riskPercent}% (analyzed in ${elapsed}ms)`,
          vscode.DiagnosticSeverity.Warning
        );
        d.source = 'CPI Defect Predictor';
        diagnostics.push(d);
      }
      diags.set(doc.uri, diagnostics);

      // 🟢🟡🔴 Color-coded risk display
      let color = 'lightgreen';
      let icon = '$(check)';
      if (riskPercent >= 70) {
        color = 'red';
        icon = '$(error)';
      } else if (riskPercent >= 40) {
        color = 'orange';
        icon = '$(alert)';
      }

      status.color = color;
      status.text = `${icon} Risk: ${riskPercent}%`;

    } catch (e) {
      diags.set(doc.uri, []);
      status.color = 'gray';
      status.text = '$(debug-disconnect) Start CPI ML server';
    }
  };

  // Helper to debounce predictions
  const schedulePredict = (doc: vscode.TextDocument) => {
    if (debounceTimer) clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => predict(doc), 600);
  };

  // React to document events
  context.subscriptions.push(diags, status);
  context.subscriptions.push(vscode.workspace.onDidOpenTextDocument(predict));
  context.subscriptions.push(vscode.workspace.onDidSaveTextDocument(predict));
  context.subscriptions.push(
    vscode.workspace.onDidChangeTextDocument((event) => {
      if (event.document === vscode.window.activeTextEditor?.document) {
        schedulePredict(event.document);
      }
    })
  );

  // Initial run
  if (vscode.window.activeTextEditor) {
    predict(vscode.window.activeTextEditor.document);
  }

  // Help command
  context.subscriptions.push(
    vscode.commands.registerCommand('cpi.explainScore', () => {
      vscode.window.showInformationMessage(
        'This risk score is computed using lightweight code metrics (LOC, braces, keywords, nesting depth) with a logistic regression model.'
      );
    })
  );
}

export function deactivate() {}
