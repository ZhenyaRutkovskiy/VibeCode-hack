window.addEventListener('load', () => {
    const ta = document.getElementById('code-editor');
    const languageSelector = document.getElementById('language-selector');
    
    if (!languageSelector) {
        return;
    }

    window.editor = CodeMirror.fromTextArea(ta, {
        mode: 'python',
        theme: 'material-darker',
        lineNumbers: true,
        indentUnit: 4,
        tabSize: 4,
        smartIndent: true,
        electricChars: true,
        matchBrackets: true,
        autoCloseBrackets: true,
        lineWrapping: true,
        extraKeys: {
            "Ctrl-Space": "autocomplete",
            "Tab": function(cm) {
                if (cm.somethingSelected()) {
                    cm.indentSelection("add");
                } else {
                    cm.replaceSelection("    ", "end");
                }
            },
            "Shift-Tab": function(cm) {
                cm.indentSelection("subtract");
            }
        },
        gutters: ["CodeMirror-linenumbers", "CodeMirror-foldgutter"],
        foldGutter: true,
        autoRefresh: true
    });
    
    window.editor.setSize('100%', 450);

    function setSampleCode(language) {
        const samples = {
            python: `def solution(x):
    return x * 2

print(solution(2))
print(solution(5))`,
            
            java: `public class Solution {
    public static int solution(int x) {
        return x * 2;
    }
    
    public static void main(String[] args) {
        System.out.println(solution(2));
        System.out.println(solution(5));
    }
}`,
            
            cpp: `#include <iostream>
using namespace std;

int solution(int x) {
    return x * 2;
}

int main() {
    cout << solution(2) << endl;
    cout << solution(5) << endl;
    return 0;
}`,
            
            c: `#include <stdio.h>

int solution(int x) {
    return x * 2;
}

int main() {
    printf("%d\\n", solution(2));
    printf("%d\\n", solution(5));
    return 0;
}`
        };
        
        window.editor.setValue(samples[language] || samples.python);
    }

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
        setSampleCode(selectedLanguage);
    });

    setSampleCode('python');
    
    setTimeout(() => {
        window.editor.focus();
    }, 500);
});