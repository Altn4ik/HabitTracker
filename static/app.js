function toggleHabit(habitId) {
    fetch(`/api/toggle/${habitId}`, { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
                return;
            }
            const el = document.getElementById(`habit-${habitId}`);
            const btn = el.querySelector('.toggle-btn');

            if (data.is_completed) {
                el.style.borderLeftColor = 'var(--success)';
                el.style.backgroundColor = '#f0fff4';
                btn.textContent = `Выполнено! (Серия: ${data.streak} дн.)`;
            } else {
                el.style.borderLeftColor = 'var(--primary)';
                el.style.backgroundColor = 'white';
                btn.textContent = 'Отметить выполнение';
            }
        })
        .catch(err => alert('Ошибка при обновлении статуса'));
}