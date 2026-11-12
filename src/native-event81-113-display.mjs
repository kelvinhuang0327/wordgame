import { nativePersonName } from './native-history-display.mjs';

// Values recovered from the hash-pinned Traditional Chinese resources.assets
// sample and root.dayevent's event81/event113 String[] prompt builders.
export const NATIVE_EVENT81_113_PROMPT_RESOURCES = Object.freeze({
  eventt810: '和',
  eventt811: '情投意合，意欲結為道侣，是否同意？',
  eventt1130: '和',
  eventt1131: '日夜相處，漸生情愫，意欲結為道侶，是否同意呢？',
});

function personById(people, id) {
  if (people instanceof Map) return people.get(id) ?? null;
  return Array.isArray(people) ? people.find((person) => person?.id === id) ?? null : null;
}

function nativePairPrompt(event, expectedEventId, firstKey, lastKey, people) {
  if (!event || event.eventId !== expectedEventId
    || !Number.isSafeInteger(event.sourceId) || event.sourceId < 0
    || !Number.isSafeInteger(event.candidateId) || event.candidateId < 0
    || event.sourceId === event.candidateId) return null;
  const source = personById(people, event.sourceId);
  const candidate = personById(people, event.candidateId);
  if (!source || !candidate) return null;
  const sourceName = nativePersonName(source);
  const candidateName = nativePersonName(candidate);
  const segments = [sourceName, NATIVE_EVENT81_113_PROMPT_RESOURCES[firstKey], candidateName,
    NATIVE_EVENT81_113_PROMPT_RESOURCES[lastKey]];
  return {
    eventId: expectedEventId,
    sourceId: event.sourceId,
    candidateId: event.candidateId,
    callbackEventIds: { accept: expectedEventId, decline: expectedEventId + 1 },
    resourceKey: `name{${event.sourceId}} + ${firstKey} + name{${event.candidateId}} + ${lastKey}`,
    segments,
    choiceSegments: [
      { text: sourceName, emphasis: true },
      { text: NATIVE_EVENT81_113_PROMPT_RESOURCES[firstKey] },
      { text: candidateName, emphasis: true },
      { text: NATIVE_EVENT81_113_PROMPT_RESOURCES[lastKey] },
    ],
    text: segments.join(''),
  };
}

export function nativeEvent81PromptDisplay(event, { people = [] } = {}) {
  return nativePairPrompt(event, 81, 'eventt810', 'eventt811', people);
}

export function nativeEvent113PromptDisplay(event, { people = [] } = {}) {
  return nativePairPrompt(event, 113, 'eventt1130', 'eventt1131', people);
}
