document.addEventListener('DOMContentLoaded', function() {
    // 检查登录状态
    checkLoginStatus();
    
    // 加载数据
    loadStats();
    loadItems();

    // 绑定事件
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
    document.getElementById('refreshBtn').addEventListener('click', function() {
        loadStats();
        loadItems();
    });
});

// 检查登录状态
async function checkLoginStatus() {
    try {
        // 如果后端返回401，说明未登录，跳转到登录页
        const response = await fetch('/api/warehouse/items');
        if (response.status === 401) {
            window.location.href = '/login';
            return;
        }
    } catch (error) {
        console.error('检查登录状态错误:', error);
    }
}

// 加载统计信息
async function loadStats() {
    try {
        const response = await fetch('/api/warehouse/stats');
        const result = await response.json();

        if (result.success) {
            const data = result.data;
            document.getElementById('totalItems').textContent = data.total_items || 0;
            document.getElementById('totalQuantity').textContent = data.total_quantity || 0;
            document.getElementById('totalCategories').textContent = data.categories ? data.categories.length : 0;
        } else {
            console.error('获取统计信息失败:', result.message);
        }
    } catch (error) {
        console.error('加载统计信息错误:', error);
    }
}

// 加载物品列表
async function loadItems() {
    const tableBody = document.getElementById('itemsTableBody');
    
    // 显示加载状态
    tableBody.innerHTML = '<tr><td colspan="10" class="loading">加载中...</td></tr>';

    try {
        const response = await fetch('/api/warehouse/items');
        
        if (response.status === 401) {
            window.location.href = '/login';
            return;
        }

        const result = await response.json();

        if (result.success && result.data) {
            if (result.data.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="10" class="loading">暂无数据</td></tr>';
            } else {
                tableBody.innerHTML = result.data.map(item => `
                    <tr>
                        <td>${item.id}</td>
                        <td>${escapeHtml(item.item_name || '')}</td>
                        <td>${escapeHtml(item.item_code || '')}</td>
                        <td>${escapeHtml(item.category || '')}</td>
                        <td>${item.quantity || 0}</td>
                        <td>${escapeHtml(item.unit || '')}</td>
                        <td>${escapeHtml(item.location || '')}</td>
                        <td>${escapeHtml(item.rfid_tag || '')}</td>
                        <td><span class="status-badge">${escapeHtml(item.status || '')}</span></td>
                        <td>${item.updated_at || ''}</td>
                    </tr>
                `).join('');
            }
        } else {
            tableBody.innerHTML = '<tr><td colspan="10" class="loading">加载失败: ' + (result.message || '未知错误') + '</td></tr>';
        }
    } catch (error) {
        console.error('加载物品列表错误:', error);
        tableBody.innerHTML = '<tr><td colspan="10" class="loading">网络错误，请稍后重试</td></tr>';
    }
}

// 退出登录
async function handleLogout() {
    if (!confirm('确定要退出登录吗？')) {
        return;
    }

    try {
        const response = await fetch('/api/logout', {
            method: 'POST'
        });

        const result = await response.json();
        
        if (result.success) {
            window.location.href = '/login';
        } else {
            alert('退出登录失败');
        }
    } catch (error) {
        console.error('退出登录错误:', error);
        // 即使出错也跳转到登录页
        window.location.href = '/login';
    }
}

// HTML转义函数，防止XSS攻击
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
