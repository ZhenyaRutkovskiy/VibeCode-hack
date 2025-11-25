window.addEventListener('load', () => {
    const ta = document.getElementById('code-editor');
    const languageSelector = document.getElementById('language-selector');
    
    if (!languageSelector) {
        console.error('Language selector not found!');
        return;
    }

    window.editor = CodeMirror.fromTextArea(ta, {
        mode: 'python',
        lineNumbers: true,
        indentUnit: 4,
        tabSize: 4
    });
    window.editor.setSize('100%', 220);

    languageSelector.addEventListener('change', (event) => {
        const selectedLanguage = event.target.value;
        let mode;

        switch (selectedLanguage) {
            case 'java':
                mode = 'text/x-java';
                break;
            case 'cpp':
                mode = 'text/x-c++src';
                break;
            case 'python':
                mode = 'python';
                break;
            case 'c':
                mode = 'text/x-csrc';
                break;
            default:
                mode = 'plaintext';
        }

        window.editor.setOption('mode', mode);
    });
});