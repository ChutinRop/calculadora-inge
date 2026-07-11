document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const expressionDisplay = document.getElementById('expression-display');
    const resultDisplay = document.getElementById('result-display');
    const keys = document.querySelectorAll('.key');
    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeIcon = document.getElementById('theme-icon');
    const historyToggleBtn = document.getElementById('history-toggle');
    const historyCloseBtn = document.getElementById('history-close');
    const historyDrawer = document.getElementById('history-drawer');
    const historyList = document.getElementById('history-list');
    const clearHistoryBtn = document.getElementById('clear-history');

    // Calculator State
    let expression = '';
    let result = '';
    let isResultDisplayed = false;
    let history = JSON.parse(localStorage.getItem('aura_calc_history')) || [];

    // Initialize Theme
    const savedTheme = localStorage.getItem('aura_calc_theme') || 'dark';
    document.body.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);

    // Render initial history
    renderHistory();

    // Event Listeners for Keys
    keys.forEach(key => {
        key.addEventListener('click', () => {
            const val = key.getAttribute('data-val');
            const action = key.getAttribute('data-action');
            handleInput(val, action);
            triggerButtonFeedback(key);
        });
    });

    // Theme Toggle Click
    themeToggleBtn.addEventListener('click', () => {
        const currentTheme = document.body.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        document.body.setAttribute('data-theme', newTheme);
        localStorage.setItem('aura_calc_theme', newTheme);
        updateThemeIcon(newTheme);
    });

    // History Toggle Click
    historyToggleBtn.addEventListener('click', () => {
        historyDrawer.classList.add('open');
    });

    historyCloseBtn.addEventListener('click', () => {
        historyDrawer.classList.remove('open');
    });

    clearHistoryBtn.addEventListener('click', () => {
        history = [];
        localStorage.setItem('aura_calc_history', JSON.stringify(history));
        renderHistory();
    });

    // Keyboard support
    document.addEventListener('keydown', (e) => {
        const key = e.key;
        let matchedKey = null;

        // Map keyboard keys to calculator actions/values
        if (key >= '0' && key <= '9') {
            matchedKey = document.getElementById(`key-${key}`);
            handleInput(key, null);
        } else if (key === '.') {
            matchedKey = document.getElementById('key-decimal');
            handleInput('.', null);
        } else if (key === '+' || key === '-' || key === '*' || key === '/') {
            const operatorIds = { '+': 'key-add', '-': 'key-subtract', '*': 'key-multiply', '/': 'key-divide' };
            matchedKey = document.getElementById(operatorIds[key]);
            handleInput(key, null);
        } else if (key === 'Enter' || key === '=') {
            e.preventDefault();
            matchedKey = document.getElementById('key-equals');
            handleInput(null, 'calculate');
        } else if (key === 'Backspace') {
            matchedKey = document.getElementById('key-backspace');
            handleInput(null, 'backspace');
        } else if (key === 'Escape' || key === 'c' || key === 'C') {
            matchedKey = document.getElementById('key-clear');
            handleInput(null, 'clear');
        } else if (key === '%') {
            matchedKey = document.getElementById('key-percent');
            handleInput('%', null);
        } else if (key === '^') {
            matchedKey = document.getElementById('key-power');
            handleInput('^', null);
        } else if (key === '(' || key === ')') {
            matchedKey = document.getElementById('key-parenthesis');
            handleInput(null, 'parenthesis');
        }

        if (matchedKey) {
            triggerButtonFeedback(matchedKey);
        }
    });

    // Logic implementation
    function handleInput(val, action) {
        // Reset display after a result has been calculated and we start entering a new number
        if (isResultDisplayed && !action && val && !isOperator(val)) {
            expression = '';
            isResultDisplayed = false;
        } else if (isResultDisplayed && val && isOperator(val)) {
            // If operator is clicked after result, chain it with previous result
            expression = result;
            isResultDisplayed = false;
        }

        if (val) {
            // Prevent consecutive operators
            if (isOperator(val)) {
                const lastChar = expression.trim().slice(-1);
                if (isOperator(lastChar) || lastChar === '.') {
                    // Replace previous operator
                    expression = expression.trim().slice(0, -1) + val;
                    updateDisplay();
                    return;
                }
            }

            // Decimal logic
            if (val === '.') {
                const parts = expression.split(/[\+\-\*\/\^]/);
                const currentNumber = parts[parts.length - 1];
                if (currentNumber.includes('.')) {
                    return; // Prevent multiple decimals in one number
                }
                if (expression === '' || isOperator(expression.slice(-1))) {
                    expression += '0';
                }
            }

            expression += val;
        } else if (action) {
            switch (action) {
                case 'clear':
                    expression = '';
                    result = '';
                    isResultDisplayed = false;
                    break;
                case 'backspace':
                    if (expression.length > 0) {
                        expression = expression.trim().slice(0, -1);
                    }
                    break;
                case 'parenthesis':
                    toggleParenthesis();
                    break;
                case 'negate':
                    negateExpression();
                    break;
                case 'sqrt':
                    applySqrt();
                    break;
                case 'calculate':
                    performCalculation();
                    break;
            }
        }

        updateDisplay();
    }

    // Toggle opening/closing parenthesis based on math syntax rules
    function toggleParenthesis() {
        if (isResultDisplayed) {
            expression = '';
            isResultDisplayed = false;
        }

        const openCount = (expression.match(/\(/g) || []).length;
        const closeCount = (expression.match(/\)/g) || []).length;
        const lastChar = expression.slice(-1);

        if (openCount > closeCount && (isDigit(lastChar) || lastChar === ')')) {
            expression += ')';
        } else {
            // If expression is empty or ends with operator/parenthesis, just add (
            if (expression === '' || isOperator(lastChar) || lastChar === '(') {
                expression += '(';
            } else {
                // If it ends with a number, add implicit multiplication
                expression += '*(';
            }
        }
    }

    // Toggle negation on the current number
    function negateExpression() {
        if (expression === '') return;

        // If result is displayed, negate the result and reset
        if (isResultDisplayed) {
            expression = (parseFloat(result) * -1).toString();
            isResultDisplayed = false;
            return;
        }

        // Find last numeric segment to negate it
        const match = expression.match(/(-?[\d.]+)(?!.*-?[\d.]+)/);
        if (match) {
            const lastNum = match[0];
            const negated = lastNum.startsWith('-') ? lastNum.substring(1) : '-' + lastNum;
            // Replace the last occurrence
            const lastIndex = expression.lastIndexOf(lastNum);
            expression = expression.substring(0, lastIndex) + negated + expression.substring(lastIndex + lastNum.length);
        }
    }

    // Apply square root function on the display
    function applySqrt() {
        if (expression === '' && result !== '') {
            expression = result;
        }

        if (expression === '') return;

        // If expression is a clean number, evaluate it directly as sqrt
        try {
            // Evaluate current expression first to get the number
            const valToEvaluate = cleanExpression(expression);
            const evaluated = eval(valToEvaluate);
            if (evaluated < 0) {
                result = 'Error';
                expression = `√(${expression})`;
                isResultDisplayed = true;
                return;
            }
            const sqrtVal = Math.sqrt(evaluated);
            result = formatResult(sqrtVal);
            expression = `√(${expression})`;
            isResultDisplayed = true;
            saveToHistory(expression, result);
        } catch (e) {
            result = 'Error';
            isResultDisplayed = true;
        }
    }

    // Core Calculation Logic
    function performCalculation() {
        if (expression === '') return;

        try {
            const cleaned = cleanExpression(expression);
            
            // Check for division by zero before evaluation
            if (/\/0(?!\d)/.test(cleaned)) {
                result = 'Indefinido';
                isResultDisplayed = true;
                saveToHistory(expression, result);
                return;
            }

            // Safe parsing using standard JS eval with verification
            // Sanitization is handled by cleanExpression which strictly replaces known tokens
            const evalResult = eval(cleaned);
            
            if (isNaN(evalResult) || !isFinite(evalResult)) {
                result = 'Error';
            } else {
                result = formatResult(evalResult);
                saveToHistory(expression, result);
            }
        } catch (error) {
            result = 'Error de sintaxis';
        }
        isResultDisplayed = true;
    }

    // Sanitization & Conversion helper for mathematical expression strings
    function cleanExpression(expr) {
        let cleaned = expr;
        
        // Handle implicit multiplication: e.g. 5(2) -> 5*(2) or (2)(3) -> (2)*(3)
        cleaned = cleaned.replace(/(\d)\(/g, '$1*(');
        cleaned = cleaned.replace(/\)(\d)/g, ')*$1');
        cleaned = cleaned.replace(/\)\(/g, ')*(');

        // Convert percentage into division by 100
        // e.g. 50% -> 50*0.01 or /100 depending on operator placement
        // For simplicity: handle % as /100
        cleaned = cleaned.replace(/%/g, '*0.01');

        // Replace custom display operator exponents with standard JS exponentation
        cleaned = cleaned.replace(/\^/g, '**');

        // Whitelist evaluation safety check: Allow only digits, basic math operations, parentheses, decimal point
        const safePattern = /^[0-9\+\-\*\/\(\)\.\s\*]+$/;
        if (!safePattern.test(cleaned)) {
            throw new Error("Invalid expression syntax");
        }
        
        // Remove trailing operator if expression ends with an operator to avoid eval errors
        cleaned = cleaned.trim();
        while (isOperator(cleaned.slice(-1))) {
            cleaned = cleaned.slice(0, -1);
        }

        // Auto close open parentheses
        const openP = (cleaned.match(/\(/g) || []).length;
        const closeP = (cleaned.match(/\)/g) || []).length;
        if (openP > closeP) {
            cleaned += ')'.repeat(openP - closeP);
        }

        return cleaned;
    }

    // Helpers
    function isOperator(char) {
        return ['+', '-', '*', '/', '^'].includes(char);
    }

    function isDigit(char) {
        return char >= '0' && char <= '9';
    }

    function formatResult(val) {
        // Prevent floating point precision errors (like 0.1 + 0.2)
        // If it is an integer, output as is. If float, limit precision to 10 decimals.
        if (Number.isInteger(val)) {
            return val.toString();
        }
        
        // Convert to string and handle length
        let formatted = parseFloat(val.toFixed(10)).toString();
        
        // Exponent format if number is extremely large or small
        if (formatted.length > 12) {
            formatted = val.toExponential(6);
        }
        
        return formatted;
    }

    function updateDisplay() {
        // Render expression with pretty operator representations
        let prettyExpression = expression
            .replace(/\*/g, ' × ')
            .replace(/\//g, ' ÷ ')
            .replace(/\+/g, ' + ')
            .replace(/\-/g, ' − ')
            .replace(/\^/g, ' ^ ');
        
        expressionDisplay.textContent = prettyExpression;
        
        // Render current result or 0 if expression is empty
        if (expression === '') {
            resultDisplay.textContent = '0';
            resultDisplay.style.fontSize = '3.2rem';
        } else {
            resultDisplay.textContent = isResultDisplayed ? result : expressionDisplay.textContent.split(' ').pop() || '0';
            
            // Handle font sizing for long results dynamically to avoid overflow
            const len = resultDisplay.textContent.length;
            if (len > 12) {
                resultDisplay.style.fontSize = '2rem';
            } else if (len > 8) {
                resultDisplay.style.fontSize = '2.6rem';
            } else {
                resultDisplay.style.fontSize = '3.2rem';
            }
        }
    }

    function updateThemeIcon(theme) {
        if (theme === 'dark') {
            themeIcon.setAttribute('name', 'sunny-outline');
        } else {
            themeIcon.setAttribute('name', 'moon-outline');
        }
    }

    // Button Click Visual Feedback
    function triggerButtonFeedback(keyElement) {
        if (!keyElement) return;
        keyElement.classList.add('clicked');
        
        // Provide standard subtle browser vibration for touch screen devices
        if (navigator.vibrate) {
            navigator.vibrate(15);
        }

        setTimeout(() => {
            keyElement.classList.remove('clicked');
        }, 150);
    }

    // History Functions
    function saveToHistory(expr, res) {
        // Avoid duplicates as last entry
        if (history.length > 0 && history[0].expr === expr) return;

        // Keep last 30 logs
        history.unshift({ expr, res });
        if (history.length > 30) history.pop();

        localStorage.setItem('aura_calc_history', JSON.stringify(history));
        renderHistory();
    }

    function renderHistory() {
        if (history.length === 0) {
            historyList.innerHTML = '<div class="empty-state">No hay operaciones recientes</div>';
            return;
        }

        historyList.innerHTML = '';
        history.forEach((item, index) => {
            const div = document.createElement('div');
            div.className = 'history-item';
            div.setAttribute('role', 'button');
            div.setAttribute('tabindex', '0');
            div.setAttribute('aria-label', `Cargar de historial: ${item.expr} es igual a ${item.res}`);
            
            let prettyExpr = item.expr
                .replace(/\*/g, ' × ')
                .replace(/\//g, ' ÷ ')
                .replace(/\+/g, ' + ')
                .replace(/\-/g, ' − ')
                .replace(/\^/g, ' ^ ');

            div.innerHTML = `
                <span class="history-expr">${prettyExpr}</span>
                <span class="history-res">${item.res}</span>
            `;

            // Clicking history item restores it
            div.addEventListener('click', () => {
                expression = item.expr;
                result = item.res;
                isResultDisplayed = true;
                updateDisplay();
                historyDrawer.classList.remove('open');
            });

            // Accessibility keyboard activation for history items
            div.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    div.click();
                }
            });

            historyList.appendChild(div);
        });
    }
});
