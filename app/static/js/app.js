/* FinTrack Main SPA Application Engine */

const API_BASE = '/api';
let authToken = localStorage.getItem('fintrack_token');
let currentUser = null;
let allCategories = [];
let searchDebounceTimeout = null;

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    // Set default month/year selectors to current date
    const now = new Date();
    document.getElementById('select-month').value = (now.getMonth() + 1).toString();
    document.getElementById('select-year').value = now.getFullYear().toString();

    if (authToken) {
        verifyAuth();
    } else {
        showAuthView();
    }
});

// Helper: API Request with JWT Authorization
async function apiRequest(endpoint, method = 'GET', data = null) {
    const headers = { 'Content-Type': 'application/json' };
    if (authToken) {
        headers['Authorization'] = `Bearer ${authToken}`;
    }

    const config = { method, headers };
    if (data) config.body = JSON.stringify(data);

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, config);
        const resData = await response.json();
        
        if (response.status === 401) {
            handleLogout();
            throw new Error(resData.error || 'Session expired');
        }

        if (!response.ok) {
            throw new Error(resData.error || 'API Request failed');
        }

        return resData;
    } catch (err) {
        throw err;
    }
}

// Authentication Handlers
function switchAuthTab(tab) {
    document.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active'));
    document.getElementById(`tab-${tab}`).classList.add('active');

    if (tab === 'login') {
        document.getElementById('login-form').style.display = 'block';
        document.getElementById('register-form').style.display = 'none';
    } else {
        document.getElementById('login-form').style.display = 'none';
        document.getElementById('register-form').style.display = 'block';
    }
    hideAlert('auth-alert');
}

async function handleLogin(e) {
    e.preventDefault();
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;

    try {
        const res = await apiRequest('/auth/login', 'POST', { email, password });
        authToken = res.token;
        localStorage.setItem('fintrack_token', authToken);
        currentUser = res.user;
        showAppView();
    } catch (err) {
        showAlert('auth-alert', err.message, 'danger');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    const username = document.getElementById('reg-username').value;
    const email = document.getElementById('reg-email').value;
    const password = document.getElementById('reg-password').value;

    try {
        const res = await apiRequest('/auth/register', 'POST', { username, email, password });
        authToken = res.token;
        localStorage.setItem('fintrack_token', authToken);
        currentUser = res.user;
        showAppView();
    } catch (err) {
        showAlert('auth-alert', err.message, 'danger');
    }
}

async function verifyAuth() {
    try {
        const res = await apiRequest('/auth/me');
        currentUser = res.user;
        showAppView();
    } catch (err) {
        showAuthView();
    }
}

function handleLogout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('fintrack_token');
    showAuthView();
}

function showAuthView() {
    document.getElementById('auth-view').style.display = 'flex';
    document.getElementById('app-view').style.display = 'none';
}

function showAppView() {
    document.getElementById('auth-view').style.display = 'none';
    document.getElementById('app-view').style.display = 'flex';

    if (currentUser) {
        document.getElementById('nav-user-name').textContent = currentUser.username;
        document.getElementById('nav-user-avatar').textContent = currentUser.username.charAt(0).toUpperCase();
    }

    loadCategories();
    loadDashboardData();
}

// Data Loaders
async function loadCategories() {
    try {
        const res = await apiRequest('/categories');
        allCategories = res.categories;
        populateCategorySelects();
    } catch (err) {
        console.error('Failed to load categories', err);
    }
}

function populateCategorySelects() {
    const txCatSelect = document.getElementById('tx-category');
    const budgetCatSelect = document.getElementById('budget-category');

    txCatSelect.innerHTML = '<option value="">Select Category</option>';
    budgetCatSelect.innerHTML = '<option value="">Select Category</option>';

    allCategories.forEach(c => {
        const opt = document.createElement('option');
        opt.value = c.id;
        opt.textContent = `${c.name} (${c.type.toUpperCase()})`;
        opt.dataset.type = c.type;
        txCatSelect.appendChild(opt);

        if (c.type === 'expense') {
            const bOpt = opt.cloneNode(true);
            budgetCatSelect.appendChild(bOpt);
        }
    });
}

function filterCategoriesByType() {
    const selectedType = document.getElementById('tx-type').value;
    const txCatSelect = document.getElementById('tx-category');

    txCatSelect.innerHTML = '<option value="">Select Category</option>';
    allCategories.filter(c => c.type === selectedType).forEach(c => {
        const opt = document.createElement('option');
        opt.value = c.id;
        opt.textContent = c.name;
        txCatSelect.appendChild(opt);
    });
}

async function loadDashboardData() {
    const month = document.getElementById('select-month').value;
    const year = document.getElementById('select-year').value;

    loadSummary(month, year);
    loadTransactions();
    loadBudgets(month, year);
    loadCategoryChart(month, year);
    loadTrendChart();
}

async function loadSummary(month, year) {
    try {
        const res = await apiRequest(`/reports/monthly-summary?month=${month}&year=${year}`);
        const s = res.summary;

        document.getElementById('val-income').textContent = `$${s.total_income.toFixed(2)}`;
        document.getElementById('sub-income').textContent = `${s.income_count} deposits this month`;

        document.getElementById('val-expense').textContent = `$${s.total_expense.toFixed(2)}`;
        document.getElementById('sub-expense').textContent = `${s.expense_count} payments this month`;

        document.getElementById('val-savings').textContent = `$${s.net_savings.toFixed(2)}`;
        document.getElementById('val-rate').textContent = `${s.savings_rate.toFixed(1)}%`;
    } catch (err) {
        console.error('Failed to load summary', err);
    }
}

async function loadTransactions() {
    const type = document.getElementById('filter-type').value;
    const search = document.getElementById('search-tx').value;

    let url = `/transactions?limit=50`;
    if (type) url += `&type=${type}`;
    if (search) url += `&search=${encodeURIComponent(search)}`;

    try {
        const res = await apiRequest(url);
        renderTransactionsTable(res.transactions);
    } catch (err) {
        console.error('Failed to load transactions', err);
    }
}

function renderTransactionsTable(transactions) {
    const tbody = document.getElementById('transactions-body');
    if (!transactions || transactions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: var(--text-muted);">No transactions found</td></tr>';
        return;
    }

    tbody.innerHTML = transactions.map(t => `
        <tr>
            <td>${t.date}</td>
            <td>
                <span class="category-pill">
                    <span style="width: 8px; height: 8px; border-radius: 50%; background-color: ${t.category_color};"></span>
                    ${t.category_name}
                </span>
            </td>
            <td>${t.description || '-'}</td>
            <td>
                <span class="${t.type === 'income' ? 'badge-income' : 'badge-expense'}">
                    ${t.type.toUpperCase()}
                </span>
            </td>
            <td style="font-weight: 600; color: ${t.type === 'income' ? '#10b981' : '#f43f5e'};">
                ${t.type === 'income' ? '+' : '-'}$${t.amount.toFixed(2)}
            </td>
            <td style="text-align: right;">
                <button class="btn btn-secondary btn-icon" title="Edit" onclick="editTransaction(${t.id})">
                    <i class="fa-solid fa-pen"></i>
                </button>
                <button class="btn btn-danger btn-icon" title="Delete" onclick="deleteTransaction(${t.id})">
                    <i class="fa-solid fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function debounceSearch() {
    clearTimeout(searchDebounceTimeout);
    searchDebounceTimeout = setTimeout(() => loadTransactions(), 300);
}

async function loadBudgets(month, year) {
    try {
        const res = await apiRequest(`/budgets?month=${month}&year=${year}`);
        renderBudgets(res.budgets);
    } catch (err) {
        console.error('Failed to load budgets', err);
    }
}

function renderBudgets(budgets) {
    const container = document.getElementById('budgets-container');
    if (!budgets || budgets.length === 0) {
        container.innerHTML = '<p style="color: var(--text-muted); font-size: 0.85rem;">No budgets set for this month.</p>';
        return;
    }

    container.innerHTML = budgets.map(b => {
        let progressClass = 'progress-normal';
        if (b.percentage_used >= 100) progressClass = 'progress-danger';
        else if (b.percentage_used >= 80) progressClass = 'progress-warning';

        return `
            <div class="budget-item">
                <div class="budget-meta">
                    <span class="budget-cat-name">${b.category_name}</span>
                    <span class="budget-amounts">
                        $${b.actual_spent.toFixed(2)} / $${b.amount_limit.toFixed(2)}
                        (${b.percentage_used}%)
                    </span>
                </div>
                <div class="progress-bar-bg">
                    <div class="progress-bar-fill ${progressClass}" style="width: ${Math.min(100, b.percentage_used)}%;"></div>
                </div>
            </div>
        `;
    }).join('');
}

async function loadCategoryChart(month, year) {
    try {
        const res = await apiRequest(`/reports/category-breakdown?month=${month}&year=${year}&type=expense`);
        renderCategoryChart(res.breakdown);
    } catch (err) {
        console.error('Failed to load category breakdown', err);
    }
}

async function loadTrendChart() {
    try {
        const res = await apiRequest('/reports/spending-trends?months=6');
        renderTrendChart(res.trends);
    } catch (err) {
        console.error('Failed to load spending trends', err);
    }
}

// Modal & Form Handlers
function openTransactionModal(txData = null) {
    document.getElementById('tx-form').reset();
    document.getElementById('tx-id').value = '';
    document.getElementById('tx-date').value = new Date().toISOString().split('T')[0];
    document.getElementById('tx-modal-title').textContent = 'New Transaction';
    hideAlert('tx-alert');

    filterCategoriesByType();

    if (txData) {
        document.getElementById('tx-modal-title').textContent = 'Edit Transaction';
        document.getElementById('tx-id').value = txData.id;
        document.getElementById('tx-type').value = txData.type;
        filterCategoriesByType();
        document.getElementById('tx-category').value = txData.category_id;
        document.getElementById('tx-amount').value = txData.amount;
        document.getElementById('tx-date').value = txData.date;
        document.getElementById('tx-desc').value = txData.description || '';
    }

    document.getElementById('tx-modal').style.display = 'flex';
}

async function saveTransaction(e) {
    e.preventDefault();
    const id = document.getElementById('tx-id').value;
    const payload = {
        type: document.getElementById('tx-type').value,
        category_id: parseInt(document.getElementById('tx-category').value),
        amount: parseFloat(document.getElementById('tx-amount').value),
        date: document.getElementById('tx-date').value,
        description: document.getElementById('tx-desc').value
    };

    try {
        if (id) {
            await apiRequest(`/transactions/${id}`, 'PUT', payload);
        } else {
            await apiRequest('/transactions', 'POST', payload);
        }
        closeModal('tx-modal');
        loadDashboardData();
    } catch (err) {
        showAlert('tx-alert', err.message, 'danger');
    }
}

async function editTransaction(id) {
    try {
        const res = await apiRequest(`/transactions/${id}`);
        openTransactionModal(res.transaction);
    } catch (err) {
        alert(err.message);
    }
}

async function deleteTransaction(id) {
    if (!confirm('Are you sure you want to delete this transaction?')) return;
    try {
        await apiRequest(`/transactions/${id}`, 'DELETE');
        loadDashboardData();
    } catch (err) {
        alert(err.message);
    }
}

function openBudgetModal() {
    document.getElementById('budget-form').reset();
    hideAlert('budget-alert');
    document.getElementById('budget-modal').style.display = 'flex';
}

async function saveBudget(e) {
    e.preventDefault();
    const payload = {
        category_id: parseInt(document.getElementById('budget-category').value),
        amount_limit: parseFloat(document.getElementById('budget-limit').value),
        month: parseInt(document.getElementById('select-month').value),
        year: parseInt(document.getElementById('select-year').value)
    };

    try {
        await apiRequest('/budgets', 'POST', payload);
        closeModal('budget-modal');
        loadDashboardData();
    } catch (err) {
        showAlert('budget-alert', err.message, 'danger');
    }
}

function openCategoryModal() {
    document.getElementById('cat-form').reset();
    hideAlert('cat-alert');
    document.getElementById('cat-modal').style.display = 'flex';
}

async function saveCategory(e) {
    e.preventDefault();
    const payload = {
        name: document.getElementById('cat-name').value,
        type: document.getElementById('cat-type').value,
        color: document.getElementById('cat-color').value
    };

    try {
        await apiRequest('/categories', 'POST', payload);
        closeModal('cat-modal');
        await loadCategories();
    } catch (err) {
        showAlert('cat-alert', err.message, 'danger');
    }
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Utility UI Functions
function showAlert(elementId, message, type = 'danger') {
    const el = document.getElementById(elementId);
    el.className = `alert-box alert-${type}`;
    el.textContent = message;
    el.style.display = 'block';
}

function hideAlert(elementId) {
    const el = document.getElementById(elementId);
    if (el) el.style.display = 'none';
}
