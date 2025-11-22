# Flask Habit Tracker Application
# Complete implementation with SQLite database

from flask import Flask, render_template_string, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import calendar
import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///habits.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Models
class Habit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    emoji = db.Column(db.String(10), default='⭐')
    color = db.Column(db.String(50), default='bg-blue-100')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completions = db.relationship('Completion', backref='habit', lazy=True, cascade='all, delete-orphan')

class Completion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(db.Integer, db.ForeignKey('habit.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    completed = db.Column(db.Boolean, default=True)

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Habits Tracker</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        .habit-checkbox {
            transition: all 0.2s;
        }
        .habit-checkbox:hover {
            transform: scale(1.1);
        }
        .chart-container {
            height: 200px;
        }
    </style>
</head>
<body class="bg-gradient-to-br from-gray-50 to-gray-100 min-h-screen">
    <div class="container mx-auto p-4 md:p-8 max-w-7xl">
        <!-- Header -->
        <div class="bg-white rounded-2xl shadow-lg p-6 mb-6">
            <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                <div>
                    <h1 class="text-3xl md:text-4xl font-bold text-gray-800 mb-2" id="currentMonth"></h1>
                    <p class="text-gray-600">Track your daily habits</p>
                </div>
                <div class="flex gap-4">
                    <div class="bg-blue-50 rounded-xl p-4 text-center">
                        <div class="text-2xl font-bold text-blue-600" id="totalHabits">0</div>
                        <div class="text-xs text-gray-600">Number of habits</div>
                    </div>
                    <div class="bg-green-50 rounded-xl p-4 text-center">
                        <div class="text-2xl font-bold text-green-600" id="completedHabits">0</div>
                        <div class="text-xs text-gray-600">Completed today</div>
                    </div>
                    <div class="bg-purple-50 rounded-xl p-4 text-center">
                        <div class="text-2xl font-bold text-purple-600" id="progressPercent">0%</div>
                        <div class="text-xs text-gray-600">Progress</div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Month Navigation -->
        <div class="bg-white rounded-2xl shadow-lg p-4 mb-6 flex items-center justify-between">
            <button onclick="changeMonth(-1)" class="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600">
                ← Previous
            </button>
            <div class="text-lg font-semibold" id="monthDisplay"></div>
            <button onclick="changeMonth(1)" class="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600">
                Next →
            </button>
        </div>

        <!-- Add Habit Form -->
        <div class="bg-white rounded-2xl shadow-lg p-6 mb-6">
            <h2 class="text-xl font-bold mb-4">Add New Habit</h2>
            <div class="flex flex-col md:flex-row gap-3">
                <input type="text" id="habitEmoji" placeholder="🎯" maxlength="2" 
                    class="w-20 px-3 py-2 border rounded-lg text-center text-2xl">
                <input type="text" id="habitName" placeholder="Enter habit name" 
                    class="flex-1 px-4 py-2 border rounded-lg">
                <button onclick="addHabit()" 
                    class="px-6 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition">
                    Add Habit
                </button>
            </div>
        </div>

        <!-- Habits Table -->
        <div class="bg-white rounded-2xl shadow-lg overflow-hidden">
            <div class="overflow-x-auto">
                <table class="w-full" id="habitsTable">
                    <thead class="bg-gray-50 border-b">
                        <tr>
                            <th class="px-4 py-3 text-left font-semibold text-gray-700 min-w-[200px]">My Habits</th>
                            <th colspan="7" class="px-2 py-3 text-center text-sm text-gray-600">Week 1</th>
                            <th colspan="7" class="px-2 py-3 text-center text-sm text-gray-600">Week 2</th>
                            <th colspan="7" class="px-2 py-3 text-center text-sm text-gray-600">Week 3</th>
                            <th colspan="7" class="px-2 py-3 text-center text-sm text-gray-600">Week 4</th>
                        </tr>
                        <tr class="bg-gray-50">
                            <th class="px-4 py-2"></th>
                            <th class="px-2 py-2 text-xs" id="dayHeaders"></th>
                        </tr>
                    </thead>
                    <tbody id="habitsBody">
                        <!-- Habits will be loaded here -->
                    </tbody>
                </table>
            </div>
        </div>

        <!-- Progress Chart -->
        <div class="bg-white rounded-2xl shadow-lg p-6 mt-6">
            <h2 class="text-xl font-bold mb-4">Monthly Progress</h2>
            <div class="chart-container">
                <canvas id="progressChart"></canvas>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        let currentDate = new Date();
        let habits = [];
        let progressChart = null;

        // Initialize
        document.addEventListener('DOMContentLoaded', function() {
            updateMonthDisplay();
            loadHabits();
        });

        function updateMonthDisplay() {
            const monthNames = ["January", "February", "March", "April", "May", "June",
                "July", "August", "September", "October", "November", "December"];
            document.getElementById('currentMonth').textContent = monthNames[currentDate.getMonth()];
            document.getElementById('monthDisplay').textContent = 
                monthNames[currentDate.getMonth()] + ' ' + currentDate.getFullYear();
            updateDayHeaders();
        }

        function updateDayHeaders() {
            const year = currentDate.getFullYear();
            const month = currentDate.getMonth();
            const daysInMonth = new Date(year, month + 1, 0).getDate();
            
            let headers = '';
            for (let i = 1; i <= daysInMonth; i++) {
                headers += `<th class="px-2 py-2 text-xs font-medium text-gray-600">${i}</th>`;
            }
            document.getElementById('dayHeaders').innerHTML = headers;
        }

        function changeMonth(delta) {
            currentDate.setMonth(currentDate.getMonth() + delta);
            updateMonthDisplay();
            loadHabits();
        }

        async function loadHabits() {
            const year = currentDate.getFullYear();
            const month = currentDate.getMonth() + 1;
            
            const response = await fetch(`/api/habits?year=${year}&month=${month}`);
            const data = await response.json();
            habits = data.habits;
            
            renderHabits(data.habits, data.completions);
            updateStats(data.habits, data.completions);
            updateChart(data.daily_stats);
        }

        function renderHabits(habits, completions) {
            const tbody = document.getElementById('habitsBody');
            const year = currentDate.getFullYear();
            const month = currentDate.getMonth();
            const daysInMonth = new Date(year, month + 1, 0).getDate();
            
            tbody.innerHTML = habits.map(habit => {
                let daysHTML = '';
                for (let day = 1; day <= daysInMonth; day++) {
                    const dateStr = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
                    const isCompleted = completions[`${habit.id}-${dateStr}`] || false;
                    daysHTML += `
                        <td class="px-2 py-2 text-center">
                            <input type="checkbox" ${isCompleted ? 'checked' : ''} 
                                onchange="toggleCompletion(${habit.id}, '${dateStr}')"
                                class="habit-checkbox w-5 h-5 cursor-pointer rounded border-gray-300 
                                text-green-500 focus:ring-green-500">
                        </td>
                    `;
                }
                
                return `
                    <tr class="border-b hover:bg-gray-50 transition">
                        <td class="px-4 py-3">
                            <div class="${habit.color} rounded-lg px-3 py-2 flex items-center justify-between group">
                                <div class="flex items-center gap-2">
                                    <span class="text-xl">${habit.emoji}</span>
                                    <span class="font-medium text-gray-800">${habit.name}</span>
                                </div>
                                <button onclick="deleteHabit(${habit.id})" 
                                    class="opacity-0 group-hover:opacity-100 px-2 py-1 bg-red-500 text-white 
                                    rounded hover:bg-red-600 text-xs transition">
                                    Delete
                                </button>
                            </div>
                        </td>
                        ${daysHTML}
                    </tr>
                `;
            }).join('');
        }

        async function addHabit() {
            const name = document.getElementById('habitName').value.trim();
            const emoji = document.getElementById('habitEmoji').value.trim() || '⭐';
            
            if (!name) {
                alert('Please enter a habit name');
                return;
            }
            
            const response = await fetch('/api/habits', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({name, emoji})
            });
            
            if (response.ok) {
                document.getElementById('habitName').value = '';
                document.getElementById('habitEmoji').value = '';
                loadHabits();
            }
        }

        async function deleteHabit(habitId) {
            if (confirm('Are you sure you want to delete this habit?')) {
                await fetch(`/api/habits/${habitId}`, {method: 'DELETE'});
                loadHabits();
            }
        }

        async function toggleCompletion(habitId, date) {
            await fetch('/api/completions', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({habit_id: habitId, date})
            });
            loadHabits();
        }

        function updateStats(habits, completions) {
            const today = new Date().toISOString().split('T')[0];
            const todayCompletions = Object.entries(completions)
                .filter(([key, val]) => val && key.includes(today)).length;
            
            document.getElementById('totalHabits').textContent = habits.length;
            document.getElementById('completedHabits').textContent = todayCompletions;
            
            const totalPossible = habits.length;
            const percentage = totalPossible > 0 ? Math.round((todayCompletions / totalPossible) * 100) : 0;
            document.getElementById('progressPercent').textContent = percentage + '%';
        }

        function updateChart(dailyStats) {
            const ctx = document.getElementById('progressChart').getContext('2d');
            
            if (progressChart) {
                progressChart.destroy();
            }
            
            const labels = dailyStats.map(d => d.day);
            const data = dailyStats.map(d => d.percentage);
            
            progressChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Daily Progress %',
                        data: data,
                        borderColor: 'rgb(34, 197, 94)',
                        backgroundColor: 'rgba(34, 197, 94, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 100
                        }
                    }
                }
            });
        }
    </script>
</body>
</html>
'''

# API Routes
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/habits', methods=['GET'])
def get_habits():
    year = int(request.args.get('year', datetime.now().year))
    month = int(request.args.get('month', datetime.now().month))
    
    habits = Habit.query.all()

    # Get completions for the month
    first_day = datetime(year, month, 1).date()
    last_day = datetime(year, month, calendar.monthrange(year, month)[1]).date()

    completions_dict = {}
    all_completions = {}
    for habit in habits:
        # All completions for this habit
        habit_completions = Completion.query.filter(
            Completion.habit_id == habit.id,
            Completion.completed == True
        ).order_by(Completion.date.asc()).all()
        all_completions[habit.id] = set(comp.date for comp in habit_completions)

        # Month completions for table
        comps = [comp for comp in habit_completions if first_day <= comp.date <= last_day]
        for comp in comps:
            key = f"{habit.id}-{comp.date}"
            completions_dict[key] = True

    # Calculate daily stats for chart
    daily_stats = []
    current_date = first_day
    while current_date <= last_day:
        day_completions = sum(1 for k, v in completions_dict.items() 
                            if v and k.endswith(str(current_date)))
        percentage = (day_completions / len(habits) * 100) if habits else 0
        daily_stats.append({
            'day': current_date.day,
            'percentage': round(percentage, 1)
        })
        current_date += timedelta(days=1)

    # Calculate streaks for each habit
    def calculate_streaks(dates):
        if not dates:
            return 0, 0
        sorted_dates = sorted(dates)
        best_streak = 0
        current_streak = 0
        streak = 1
        for i in range(1, len(sorted_dates)):
            if (sorted_dates[i] - sorted_dates[i-1]).days == 1:
                streak += 1
            else:
                best_streak = max(best_streak, streak)
                streak = 1
        best_streak = max(best_streak, streak)

        # Current streak: count back from today
        today = datetime.now().date()
        current_streak = 0
        for offset in range(len(sorted_dates)):
            check_date = today - timedelta(days=offset)
            if check_date in dates:
                current_streak += 1
            else:
                break
        return current_streak, best_streak

    habits_data = []
    for h in habits:
        streak, best_streak = calculate_streaks(all_completions.get(h.id, set()))
        habits_data.append({
            'id': h.id,
            'name': h.name,
            'emoji': h.emoji,
            'color': h.color,
            'streak': streak,
            'best_streak': best_streak
        })

    return jsonify({
        'habits': habits_data,
        'completions': completions_dict,
        'daily_stats': daily_stats
    })

@app.route('/api/habits', methods=['POST'])
def create_habit():
    data = request.json
    colors = ['bg-orange-100', 'bg-blue-100', 'bg-purple-100', 'bg-green-100', 
              'bg-yellow-100', 'bg-red-100', 'bg-pink-100', 'bg-indigo-100']
    
    habit = Habit(
        name=data['name'],
        emoji=data.get('emoji', '⭐'),
        color=colors[len(Habit.query.all()) % len(colors)]
    )
    db.session.add(habit)
    db.session.commit()
    
    return jsonify({'id': habit.id}), 201

@app.route('/api/habits/<int:habit_id>', methods=['DELETE'])
def delete_habit(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    db.session.delete(habit)
    db.session.commit()
    return '', 204

@app.route('/api/completions', methods=['POST'])
def toggle_completion():
    data = request.json
    habit_id = data['habit_id']
    date = datetime.strptime(data['date'], '%Y-%m-%d').date()
    
    completion = Completion.query.filter_by(
        habit_id=habit_id,
        date=date
    ).first()
    
    if completion:
        db.session.delete(completion)
    else:
        completion = Completion(habit_id=habit_id, date=date)
        db.session.add(completion)
    
    db.session.commit()
    return jsonify({'success': True})

# Initialize database
with app.app_context():
    db.create_all()
    
    # Add sample habits if database is empty
    if Habit.query.count() == 0:
        sample_habits = [
            {'name': 'Wake up at 6h AM', 'emoji': '☀️', 'color': 'bg-orange-100'},
            {'name': 'Gym', 'emoji': '💪', 'color': 'bg-blue-100'},
            {'name': 'Exam preparation', 'emoji': '📚', 'color': 'bg-purple-100'},
            {'name': 'Budget Tracking', 'emoji': '💰', 'color': 'bg-green-100'},
        ]
        
        for habit_data in sample_habits:
            habit = Habit(**habit_data)
            db.session.add(habit)
        
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True, port=5000)