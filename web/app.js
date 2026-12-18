/**
 * QuickBasket Support Copilot - vanilla JS UI
 * Uses only safe DOM APIs (textContent) for rendering messages.
 */
(() => {
  'use strict';

  const STORAGE_KEY = 'qb_thread_id';
  const MAX_MESSAGE_LENGTH = 2000;

  const healthDot = document.getElementById('health-dot');
  const healthText = document.getElementById('health-text');
  const threadIdDisplay = document.getElementById('thread-id-display');
  const transcript = document.getElementById('chat-transcript');
  const chatForm = document.getElementById('chat-form');
  const messageInput = document.getElementById('message-input');
  const sendBtn = document.getElementById('send-btn');
  const newChatBtn = document.getElementById('new-chat-btn');
  const loadingIndicator = document.getElementById('loading-indicator');
  const loadingText = document.getElementById('loading-text');
  const errorBanner = document.getElementById('error-banner');
  const charCount = document.getElementById('char-count');
  const approvalBanner = document.getElementById('approval-banner');
  const approvalText = document.getElementById('approval-text');
  const approveBtn = document.getElementById('approve-btn');
  const rejectBtn = document.getElementById('reject-btn');
  const quickActionButtons = Array.from(document.querySelectorAll('[data-template]'));

  const state = {
    threadId: loadThreadId(),
    isLoading: false,
    pendingApproval: false,
  };

  function loadThreadId() {
    try {
      const value = window.localStorage.getItem(STORAGE_KEY);
      if (typeof value === 'string' && value.trim()) {
        return value.trim();
      }
    } catch (_) {
      // Ignore storage errors (private mode / blocked storage).
    }
    return null;
  }

  function saveThreadId(threadId) {
    state.threadId = threadId || null;
    if (threadIdDisplay) {
      threadIdDisplay.textContent = state.threadId || 'new';
      threadIdDisplay.title = state.threadId || 'A new thread will be created on first message';
    }
    try {
      if (state.threadId) {
        window.localStorage.setItem(STORAGE_KEY, state.threadId);
      } else {
        window.localStorage.removeItem(STORAGE_KEY);
      }
    } catch (_) {
      // Ignore storage errors.
    }
  }

  function setHealth(status, label) {
    if (healthDot) healthDot.dataset.status = status;
    if (healthText) healthText.textContent = label;
  }

  function setLoading(isLoading, label) {
    state.isLoading = isLoading;
    if (loadingIndicator) loadingIndicator.hidden = !isLoading;
    if (loadingText) loadingText.textContent = label || 'Copilot is thinking...';
    if (sendBtn) sendBtn.disabled = isLoading;
    if (messageInput) messageInput.disabled = isLoading;
    if (newChatBtn) newChatBtn.disabled = isLoading;
    if (approveBtn) approveBtn.disabled = isLoading || !state.pendingApproval;
    if (rejectBtn) rejectBtn.disabled = isLoading || !state.pendingApproval;
    quickActionButtons.forEach((btn) => { btn.disabled = isLoading; });
  }

  function showError(message) {
    if (!errorBanner) return;
    errorBanner.textContent = message || '';
    errorBanner.hidden = !message;
  }

  function clearError() {
    showError('');
  }

  function showApproval(show, message) {
    state.pendingApproval = Boolean(show);
    if (approvalBanner) approvalBanner.hidden = !show;
    if (approvalText) {
      approvalText.textContent = message || 'The copilot wants to issue a refund. Review the chat and approve or reject.';
    }
    if (approveBtn) approveBtn.disabled = state.isLoading || !show;
    if (rejectBtn) rejectBtn.disabled = state.isLoading || !show;
  }

  function scrollTranscriptToBottom() {
    if (!transcript) return;
    transcript.scrollTop = transcript.scrollHeight;
  }

  function createMessageElement(role, text) {
    const wrapper = document.createElement('div');
    wrapper.className = 'message ' + (role === 'user' ? 'message-user' : 'message-assistant');

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.setAttribute('aria-hidden', 'true');
    avatar.textContent = role === 'user' ? 'You' : 'QB';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    const roleLabel = document.createElement('p');
    roleLabel.className = 'message-role';
    roleLabel.textContent = role === 'user' ? 'You' : 'Copilot';

    const body = document.createElement('p');
    body.className = 'message-text';
    // SAFE: textContent prevents XSS; never use innerHTML for message content.
    body.textContent = String(text ?? '');

    bubble.appendChild(roleLabel);
    bubble.appendChild(body);
    wrapper.appendChild(avatar);
    wrapper.appendChild(bubble);
    return wrapper;
  }

  function appendMessage(role, text) {
    if (!transcript) return;
    transcript.appendChild(createMessageElement(role, text));
    scrollTranscriptToBottom();
  }

  function resetTranscript() {
    if (!transcript) return;
    while (transcript.firstChild) {
      transcript.removeChild(transcript.firstChild);
    }
    appendMessage('assistant', 'Assalam-o-Alaikum. I can help with QuickBasket order status, product questions, refund eligibility, and support tickets. Share an order ID (like QB-1001) or ask a question.');
  }

  function updateCharCount() {
    if (!charCount || !messageInput) return;
    charCount.textContent = String(messageInput.value.length);
  }

  function normalizeError(err) {
    if (err && typeof err.message === 'string' && err.message.trim()) {
      return err.message;
    }
    return 'Something went wrong. Please try again.';
  }

  async function parseJsonSafe(response) {
    try {
      return await response.json();
    } catch (_) {
      return null;
    }
  }

  async function postChat(payload) {
    const response = await fetch('/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    const data = await parseJsonSafe(response);
    if (!response.ok) {
      let detail = 'Request failed (' + response.status + ').';
      if (data && typeof data.detail === 'string') {
        detail = data.detail;
      } else if (data && Array.isArray(data.detail) && data.detail.length > 0) {
        detail = 'Please check your message and try again.';
      }
      throw new Error(detail);
    }
    return data || {};
  }

  function handleChatResponse(data) {
    if (data && typeof data.thread_id === 'string' && data.thread_id.trim()) {
      saveThreadId(data.thread_id);
    }

    const reply = (data && typeof data.reply === 'string') ? data.reply : '';
    if (reply) {
      appendMessage('assistant', reply);
    }

    if (data && data.status === 'needs_approval') {
      showApproval(true, reply || 'Refund approval required before issuing refund.');
    } else {
      showApproval(false);
    }
  }

  async function sendMessage(text) {
    const message = String(text || '').trim();
    if (!message) {
      showError('Please type a message before sending.');
      return;
    }
    if (message.length > MAX_MESSAGE_LENGTH) {
      showError('Message is too long. Please keep it under 2000 characters.');
      return;
    }
    if (state.isLoading) return;

    clearError();
    showApproval(false);
    appendMessage('user', message);
    setLoading(true, 'Copilot is thinking...');

    try {
      const payload = { message: message };
      if (state.threadId) payload.thread_id = state.threadId;
      const data = await postChat(payload);
      handleChatResponse(data);
    } catch (err) {
      showError(normalizeError(err));
    } finally {
      setLoading(false);
    }
  }

  async function sendDecision(decision) {
    if (!state.threadId) {
      showError('No active thread to approve or reject.');
      return;
    }
    if (state.isLoading) return;

    clearError();
    setLoading(true, decision === 'approve' ? 'Submitting approval...' : 'Submitting rejection...');

    const label = decision === 'approve' ? 'Approved refund.' : 'Rejected refund.';
    appendMessage('user', label);

    try {
      const data = await postChat({ thread_id: state.threadId, decision: decision });
      handleChatResponse(data);
    } catch (err) {
      showError(normalizeError(err));
      // Keep approval banner visible so staff can retry.
      showApproval(true, approvalText ? approvalText.textContent : undefined);
    } finally {
      setLoading(false);
    }
  }

  function resetChat() {
    if (state.isLoading) return;
    clearError();
    showApproval(false);
    saveThreadId(null);
    resetTranscript();
    if (messageInput) {
      messageInput.value = '';
      updateCharCount();
      messageInput.focus();
    }
  }

  async function checkHealth() {
    setHealth('checking', 'Checking...');
    try {
      const response = await fetch('/health', { headers: { 'Accept': 'application/json' } });
      if (!response.ok) throw new Error('Health check failed');
      const data = await parseJsonSafe(response);
      if (data && data.status === 'ok') {
        setHealth('ok', 'Online');
        return;
      }
      throw new Error('Unexpected health response');
    } catch (_) {
      setHealth('error', 'Offline');
    }
  }

  function bindEvents() {
    if (chatForm) {
      chatForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        const text = messageInput ? messageInput.value : '';
        if (messageInput) {
          messageInput.value = '';
          updateCharCount();
        }
        await sendMessage(text);
      });
    }

    if (newChatBtn) {
      newChatBtn.addEventListener('click', resetChat);
    }

    if (approveBtn) {
      approveBtn.addEventListener('click', () => { void sendDecision('approve'); });
    }

    if (rejectBtn) {
      rejectBtn.addEventListener('click', () => { void sendDecision('reject'); });
    }

    if (messageInput) {
      messageInput.addEventListener('input', updateCharCount);
      messageInput.addEventListener('keydown', (event) => {
        if (event.key === 'Enter' && !event.shiftKey) {
          event.preventDefault();
          if (chatForm && typeof chatForm.requestSubmit === 'function') {
            chatForm.requestSubmit();
          } else if (chatForm) {
            chatForm.dispatchEvent(new Event('submit', { cancelable: true }));
          }
        }
      });
    }

    quickActionButtons.forEach((button) => {
      button.addEventListener('click', () => {
        const template = button.getAttribute('data-template') || '';
        if (!messageInput) return;
        messageInput.value = template;
        updateCharCount();
        messageInput.focus();
        // Place cursor at end for templates that expect extra input.
        const end = messageInput.value.length;
        messageInput.setSelectionRange(end, end);
      });
    });
  }

  function init() {
    saveThreadId(state.threadId);
    updateCharCount();
    bindEvents();
    void checkHealth();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
