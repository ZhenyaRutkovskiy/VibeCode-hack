window.addEventListener('load', () => {
const ta = document.getElementById('code-editor');
window.editor = CodeMirror.fromTextArea(ta, {
mode: 'python',
lineNumbers: true,
indentUnit: 4,
tabSize: 4
});
window.editor.setSize('100%', 220);
});