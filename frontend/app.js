// API base URL
const API_BASE = '/api';

// Global state
let currentMeetingId = null;

// Tab switching
document.querySelectorAll('.tab-button').forEach(button => {
    button.addEventListener('click', () => {
        const tabName = button.dataset.tab;
        switchTab(tabName);
    });
});

function switchTab(tabName) {
    // Update buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.tab === tabName) {
            btn.classList.add('active');
        }
    });

    // Update content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(tabName).classList.add('active');

    // Load data if needed
    if (tabName === 'meetings-list') {
        loadMeetings();
    }
}

// Meeting form submission
document.getElementById('meeting-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const title = document.getElementById('meeting-title').value;
    const transcript = document.getElementById('transcript').value;

    if (!transcript.trim()) {
        showError('Transcript cannot be empty');
        return;
    }

    try {
        hideError();
        showLoading(true);

        // Create meeting
        const createResponse = await fetch(`${API_BASE}/meetings`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title, transcript })
        });

        if (!createResponse.ok) {
            const error = await createResponse.json();
            throw new Error(error.detail || 'Failed to create meeting');
        }

        const meeting = await createResponse.json();
        currentMeetingId = meeting.id;

        // Summarize meeting
        const summarizeResponse = await fetch(`${API_BASE}/meetings/${meeting.id}/summarize`, {
            method: 'POST'
        });

        if (!summarizeResponse.ok) {
            const error = await summarizeResponse.json();
            throw new Error(error.detail || 'Failed to summarize meeting');
        }

        const summary = await summarizeResponse.json();

        // Display results
        displayMeetingResults(meeting, summary);
        showLoading(false);

    } catch (error) {
        showLoading(false);
        showError(error.message);
    }
});

function displayMeetingResults(meeting, summary) {
    // Hide form, show results
    document.getElementById('meeting-form').parentElement.style.display = 'none';
    document.getElementById('meeting-results').style.display = 'block';

    // Meeting info
    document.getElementById('result-title').textContent = meeting.title;
    document.getElementById('result-date').textContent = formatDate(meeting.created_at);

    // Summary
    document.getElementById('summary-text').textContent = summary.summary;

    // Decisions
    if (summary.decisions && summary.decisions.length > 0) {
        document.getElementById('decisions-section').style.display = 'block';
        const decisionsList = document.getElementById('decisions-list');
        decisionsList.innerHTML = '';
        summary.decisions.forEach(decision => {
            const li = document.createElement('li');
            li.textContent = decision;
            decisionsList.appendChild(li);
        });
    } else {
        document.getElementById('decisions-section').style.display = 'none';
    }

    // Agenda coverage
    if (summary.agenda_coverage && summary.agenda_coverage !== 'no agenda provided') {
        document.getElementById('agenda-section').style.display = 'block';
        document.getElementById('agenda-text').textContent = summary.agenda_coverage;
    } else {
        document.getElementById('agenda-section').style.display = 'none';
    }

    // Action items
    displayActionItems(summary.action_items, meeting.id);
}

async function displayActionItems(actionItems, meetingId) {
    const container = document.getElementById('action-items-list');
    container.innerHTML = '';

    if (!actionItems || actionItems.length === 0) {
        container.innerHTML = '<p class="empty-state">No action items identified</p>';
        return;
    }

    // Fetch full action items from server to get IDs
    const response = await fetch(`${API_BASE}/action-items?meeting_id=${meetingId}`);
    const fullActionItems = await response.json();

    fullActionItems.forEach(item => {
        const actionItemEl = createActionItemElement(item);
        container.appendChild(actionItemEl);
    });
}

function createActionItemElement(item) {
    const div = document.createElement('div');
    div.className = `action-item ${item.is_done ? 'done' : ''}`;
    div.dataset.itemId = item.id;

    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.className = 'action-item-checkbox';
    checkbox.checked = item.is_done;
    checkbox.addEventListener('change', () => toggleActionItem(item.id));

    const content = document.createElement('div');
    content.className = 'action-item-content';

    const description = document.createElement('div');
    description.className = 'action-item-description';
    description.textContent = item.description;

    const meta = document.createElement('div');
    meta.className = 'action-item-meta';

    if (item.owner) {
        const owner = document.createElement('span');
        owner.innerHTML = `<strong>Owner:</strong> ${item.owner}`;
        meta.appendChild(owner);
    }

    if (item.due_hint) {
        const due = document.createElement('span');
        due.innerHTML = `<strong>Due:</strong> ${item.due_hint}`;
        meta.appendChild(due);
    }

    content.appendChild(description);
    if (meta.children.length > 0) {
        content.appendChild(meta);
    }

    div.appendChild(checkbox);
    div.appendChild(content);

    return div;
}

async function toggleActionItem(itemId) {
    try {
        const response = await fetch(`${API_BASE}/action-items/${itemId}/toggle`, {
            method: 'PATCH'
        });

        if (!response.ok) {
            throw new Error('Failed to update action item');
        }

        const updatedItem = await response.json();

        // Update UI
        const itemEl = document.querySelector(`.action-item[data-item-id="${itemId}"]`);
        if (itemEl) {
            if (updatedItem.is_done) {
                itemEl.classList.add('done');
            } else {
                itemEl.classList.remove('done');
            }
        }

    } catch (error) {
        showError('Failed to update action item: ' + error.message);
    }
}

async function loadMeetings() {
    try {
        const response = await fetch(`${API_BASE}/meetings`);
        if (!response.ok) {
            throw new Error('Failed to load meetings');
        }

        const meetings = await response.json();
        displayMeetingsList(meetings);

    } catch (error) {
        showError('Failed to load meetings: ' + error.message);
    }
}

function displayMeetingsList(meetings) {
    const container = document.getElementById('meetings-container');

    if (meetings.length === 0) {
        container.innerHTML = '<div class="empty-state"><p>No meetings yet. Create your first meeting!</p></div>';
        return;
    }

    container.innerHTML = '';
    meetings.forEach(meeting => {
        const card = createMeetingCard(meeting);
        container.appendChild(card);
    });
}

function createMeetingCard(meeting) {
    const card = document.createElement('div');
    card.className = 'meeting-card';
    card.onclick = () => viewMeeting(meeting.id);

    const title = document.createElement('div');
    title.className = 'meeting-card-title';
    title.textContent = meeting.title;

    const date = document.createElement('div');
    date.className = 'meeting-card-date';
    date.textContent = formatDate(meeting.created_at);

    const summary = document.createElement('div');
    summary.className = 'meeting-card-summary';
    if (meeting.summary) {
        summary.textContent = truncate(meeting.summary, 150);
    } else {
        summary.textContent = 'Not yet summarized';
        summary.style.fontStyle = 'italic';
        summary.style.color = '#999';
    }

    card.appendChild(title);
    card.appendChild(date);
    card.appendChild(summary);

    return card;
}

async function viewMeeting(meetingId) {
    try {
        const response = await fetch(`${API_BASE}/meetings/${meetingId}`);
        if (!response.ok) {
            throw new Error('Failed to load meeting');
        }

        const meeting = await response.json();

        // Get decisions from JSON string
        let decisions = [];
        if (meeting.decisions) {
            try {
                decisions = JSON.parse(meeting.decisions);
            } catch (e) {
                console.error('Failed to parse decisions:', e);
            }
        }

        // Switch to new meeting tab and display results
        switchTab('new-meeting');

        const summary = {
            summary: meeting.summary || 'Not yet summarized',
            decisions: decisions,
            action_items: meeting.action_items,
            agenda_coverage: meeting.agenda_coverage
        };

        displayMeetingResults(meeting, summary);

    } catch (error) {
        showError('Failed to load meeting: ' + error.message);
    }
}

function resetForm() {
    document.getElementById('meeting-form').reset();
    document.getElementById('meeting-form').parentElement.style.display = 'block';
    document.getElementById('meeting-results').style.display = 'none';
    currentMeetingId = null;
}

function showLoading(show) {
    document.getElementById('loading').style.display = show ? 'block' : 'none';
}

function showError(message) {
    const errorEl = document.getElementById('error-message');
    errorEl.textContent = message;
    errorEl.style.display = 'block';
}

function hideError() {
    document.getElementById('error-message').style.display = 'none';
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function truncate(text, maxLength) {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}

// Load meetings on page load if on that tab
if (document.querySelector('.tab-button[data-tab="meetings-list"]').classList.contains('active')) {
    loadMeetings();
}
