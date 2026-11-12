import { nativeInfoPersonName, nativePersonName } from './native-history-display.mjs';

// Hash-pinned by analyze_native_event51_callbacks.py against the installed
// Traditional Chinese resources.assets sample.
export const NATIVE_EVENT51_PROMPT_RESOURCES = Object.freeze({
  eventt510: '名叫',
  eventt511: '的年輕人聲稱自己曾受',
  eventt512: '的恩惠，希望拜入他的門下，是否同意呢',
});

function personById(people, id) {
  if (people instanceof Map) return people.get(id) ?? null;
  return Array.isArray(people) ? people.find((person) => person?.id === id) ?? null : null;
}

/**
 * Rebuild root.dayevent's five String[] elements for event51. The native
 * `info{ID}` and `name{ID}` tokens deliberately use different name resolvers.
 * Only the verified info token receives an ID for the local detail control.
 */
export function nativeEvent51PromptDisplay(event, { people = [] } = {}) {
  if (!event || event.eventId !== 51
    || !Number.isSafeInteger(event.callerId) || event.callerId < 0
    || !Number.isSafeInteger(event.newPersonId) || event.newPersonId < 0
    || event.callerId === event.newPersonId) return null;

  const caller = personById(people, event.callerId);
  const newcomer = personById(people, event.newPersonId);
  const newcomerInfo = nativeInfoPersonName(newcomer);
  const callerName = nativePersonName(caller);
  const segments = [
    NATIVE_EVENT51_PROMPT_RESOURCES.eventt510,
    newcomerInfo,
    NATIVE_EVENT51_PROMPT_RESOURCES.eventt511,
    callerName,
    NATIVE_EVENT51_PROMPT_RESOURCES.eventt512,
  ];

  return {
    eventId: 51,
    callerId: event.callerId,
    newPersonId: event.newPersonId,
    resourceKey: `eventt510 + info{${event.newPersonId}} + eventt511 + name{${event.callerId}} + eventt512`,
    tokenValues: { info: newcomerInfo, name: callerName },
    segments,
    choiceSegments: [
      { text: NATIVE_EVENT51_PROMPT_RESOURCES.eventt510 },
      { text: newcomerInfo, emphasis: true, infoPersonId: event.newPersonId },
      { text: NATIVE_EVENT51_PROMPT_RESOURCES.eventt511 },
      { text: callerName, emphasis: true },
      { text: NATIVE_EVENT51_PROMPT_RESOURCES.eventt512 },
    ],
    text: segments.join(''),
  };
}
