import { useId, useRef, useState, type ReactNode, type RefObject } from 'react';
import { createPortal } from 'react-dom';
import { useLocation, useNavigate } from 'react-router-dom';
import * as Popover from '@radix-ui/react-popover';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { ChevronRight, Pencil } from 'lucide-react';
import { startChosenCards } from 'src/api/run';
import FieldValue from 'src/components/run/FieldValue';
import { RATING_TIERS } from 'src/components/run/ratingTiers';
import BottomSheet from 'src/components/ui/BottomSheet';
import ChangeBadge from 'src/components/ui/ChangeBadge';
import KeyButton from 'src/components/ui/KeyButton';
import MasteryCircle from 'src/components/ui/MasteryCircle';
import PromptMark from 'src/components/ui/PromptMark';
import RatingMark from 'src/components/ui/RatingMark';
import Scrim from 'src/components/ui/Scrim';
import type { components } from 'src/api/types';
import { CHANGE_KINDS, CHANGE_WORDS, countChanges, type ChangeKind } from 'src/lib/changeKinds';
import { failureSentence } from 'src/lib/failureSentence';
import { fieldLabel } from 'src/lib/fieldLabel';
import { returnAddressParams } from 'src/lib/returnTo';
import { useViewParams } from 'src/lib/viewParams';
import { useUserGuard } from 'src/lib/viewer';

type RunBreakdownRead = components['schemas']['RunBreakdownRead'];
type BreakdownCard = components['schemas']['BreakdownCard'];
type BreakdownAttempt = components['schemas']['BreakdownAttempt'];
type FieldReadinessDelta = components['schemas']['FieldReadinessDelta'];
type ResolvedFieldValue = components['schemas']['ResolvedFieldValue'];

type OrderKey = 'mastery' | 'gains' | 'drops';

const ORDER_OPTIONS: { key: OrderKey; label: string }[] = [
  { key: 'mastery', label: 'Mastery' },
  { key: 'gains', label: 'Gains' },
  { key: 'drops', label: 'Drops' },
];

const BLOCK_CLASS = 'tappable-sm bg-(--color-surface) text-(--color-ink)';
const BLOCK_PRESSED_CLASS = 'tappable-sm tappable-pressed bg-(--color-ink) text-(--color-surface)';
const SIDE_HEADING_CLASS = 'ruled-bottom pt-2.5 pb-2 text-sm font-semibold';
const NOT_ASKED = 'not asked';

function readOrder(params: URLSearchParams): OrderKey {
  const order = params.get('order');
  return order === 'gains' || order === 'drops' ? order : 'mastery';
}

function orderCards(cards: BreakdownCard[], order: OrderKey): BreakdownCard[] {
  const sorted = [...cards];
  if (order === 'gains') sorted.sort((a, b) => b.delta - a.delta);
  else if (order === 'drops') sorted.sort((a, b) => a.delta - b.delta);
  else sorted.sort((a, b) => a.readiness - b.readiness);
  return sorted;
}

/** The card's name in its row: the value of its deck's first field alone, or "Untitled card"
 * when that value is blank. */
function cardTitle(card: BreakdownCard): string {
  return card.primary_field.value || 'Untitled card';
}

function ratingWord(rating: number | null): string {
  return RATING_TIERS.find((tier) => tier.rating === rating)?.label ?? NOT_ASKED;
}

/** The field's value as the attempts carry it, or undefined when no attempt names the field. */
function fieldValue(
  card: BreakdownCard,
  field: FieldReadinessDelta,
): ResolvedFieldValue | undefined {
  for (const attempt of card.attempts) {
    const named = [...attempt.prompts, ...attempt.answers].find(
      (value) => value.field_def_id === field.field_def_id,
    );
    if (named) return named;
  }
  return undefined;
}

function SheetField({
  field,
  value,
  attempts,
}: {
  field: FieldReadinessDelta;
  value: ResolvedFieldValue;
  attempts: BreakdownAttempt[];
}) {
  const named = (candidate: ResolvedFieldValue) => candidate.field_def_id === field.field_def_id;
  const marks = attempts.map((attempt) => {
    if (field.side === 'prompt') {
      const shown = attempt.prompts.some(named);
      return {
        id: attempt.run_card_id,
        word: shown ? 'shown' : 'not shown',
        mark: <PromptMark shown={shown} />,
      };
    }
    const rating = attempt.answers.find(named)?.rating ?? null;
    return {
      id: attempt.run_card_id,
      word: ratingWord(rating),
      mark: <RatingMark rating={rating} />,
    };
  });

  return (
    <div className="flex flex-col gap-1 pt-2.5 pb-3">
      <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1">
        <span className="min-w-0 flex-1 text-label break-words text-(--color-aside)">
          {fieldLabel(field.name)}
        </span>
        <span
          role="img"
          aria-label={`${field.name}: ${marks.map((mark) => mark.word).join(', then ')}`}
          className="flex max-w-full shrink-0 flex-wrap items-center gap-1"
        >
          {marks.map((mark) => (
            <span key={mark.id} className="flex w-[0.8125rem] justify-center">
              {mark.mark}
            </span>
          ))}
        </span>
        <span aria-hidden="true" className="w-1" />
        <MasteryCircle readiness={field.readiness} size="row" change={field.change} />
      </div>
      <FieldValue field={value} labeled={false} />
    </div>
  );
}

function KeyEntry({ mark, word }: { mark: ReactNode; word: string }) {
  return (
    <span className="flex items-center gap-1.5">
      {mark}
      <span>{word}</span>
    </span>
  );
}

function MarksKey() {
  return (
    <>
      <div className="font-semibold">Prompt</div>
      <div className="flex flex-wrap gap-x-3.5 gap-y-1.5">
        <KeyEntry mark={<PromptMark shown />} word="shown" />
        <KeyEntry mark={<PromptMark shown={false} />} word="not shown" />
      </div>
      <div className="mt-1 font-semibold">Answer</div>
      <div className="flex flex-wrap gap-x-3.5 gap-y-1.5">
        {RATING_TIERS.map((tier) => (
          <KeyEntry
            key={tier.rating}
            mark={<RatingMark rating={tier.rating} />}
            word={tier.label}
          />
        ))}
        <KeyEntry mark={<RatingMark rating={null} />} word={NOT_ASKED} />
      </div>
    </>
  );
}

function CardSheetContent({
  card,
  titleId,
  panelRef,
  onEdit,
}: {
  card: BreakdownCard;
  titleId: string;
  /** The sheet's panel, which the key dims. */
  panelRef: RefObject<HTMLDivElement | null>;
  onEdit: () => void;
}) {
  const [keyOpen, setKeyOpen] = useState(false);
  const keyRingRef = useRef<HTMLSpanElement>(null);

  const shownFields = card.fields.flatMap((field) => {
    const value = fieldValue(card, field);
    return value ? [{ field, value }] : [];
  });
  const fieldsOf = (side: FieldReadinessDelta['side']) => (
    <div className="divide-y divide-(--color-line)">
      {shownFields
        .filter(({ field }) => field.side === side)
        .map(({ field, value }) => (
          <SheetField
            key={field.field_def_id}
            field={field}
            value={value}
            attempts={card.attempts}
          />
        ))}
    </div>
  );

  return (
    <>
      {/* The title is never narrower than its longest word, so the circle wraps beneath it
          once that word no longer fits beside it. */}
      <div className="flex flex-wrap items-center gap-3">
        <h2
          id={titleId}
          className="max-w-full flex-1 text-2xl font-bold break-words text-(--color-ink)"
        >
          {cardTitle(card)}
        </h2>
        <MasteryCircle readiness={card.readiness} size="sheet" change={card.change} />
      </div>
      {/* Padded out to the sheet's edge, or scrolling would clip the "i" off the card's corner. */}
      <div className="-mx-4 -mt-3.25 max-h-[65vh] overflow-y-auto px-4 pt-3.25">
        <div className="outlined-ink relative rounded-block bg-(--color-surface) px-4 text-(--color-ink)">
          <Popover.Root open={keyOpen} onOpenChange={setKeyOpen}>
            <span
              ref={keyRingRef}
              className="absolute -top-3.25 -left-3.25 block rounded-[0.9375rem] bg-(--color-surface) p-0.5"
            >
              <Popover.Trigger asChild>
                <KeyButton open={keyOpen} />
              </Popover.Trigger>
            </span>
            {/* In a portal, since the sheet's panel starts a stacking context beneath the scrim. */}
            <Popover.Portal>
              <Popover.Content
                aria-label="Key"
                side="bottom"
                align="start"
                sideOffset={-3}
                alignOffset={23}
                collisionPadding={16}
                onInteractOutside={(event) => {
                  // Radix counts a press on the "i" as outside the key, and would then leave focus
                  // where the press put it; the "i" closes the key itself, and focus returns to it.
                  if (keyRingRef.current?.contains(event.target as Node)) event.preventDefault();
                }}
                className="tappable z-60 flex max-h-(--radix-popover-content-available-height) w-60 max-w-(--radix-popover-content-available-width) flex-col gap-2 overflow-y-auto rounded-2xl bg-(--color-surface) px-3.5 py-3 text-label text-(--color-ink) focus:outline-none"
              >
                {/* A portal of its own, since the wrapper Radix positions the key in is moved by a
                    transform, which would place a fixed scrim inside it by the wrapper and not by
                    the window. Radix still counts a press on it as inside the key and the sheet,
                    by React's tree, so the press closes the key alone. */}
                {createPortal(
                  <Scrim lit={[keyRingRef]} dims={panelRef} onDismiss={() => setKeyOpen(false)} />,
                  document.body,
                )}
                <MarksKey />
              </Popover.Content>
            </Popover.Portal>
          </Popover.Root>
          <h3 className={SIDE_HEADING_CLASS}>Prompt</h3>
          {fieldsOf('prompt')}
          <h3 className={`${SIDE_HEADING_CLASS} border-t border-(--color-line)`}>Answer</h3>
          {fieldsOf('answer')}
        </div>
      </div>
      <button
        type="button"
        onClick={onEdit}
        className="tappable-sm flex h-10 shrink-0 items-center gap-1.5 self-start rounded-full bg-(--color-surface) px-3.5 text-body font-semibold text-(--color-ink)"
      >
        <Pencil aria-hidden="true" className="size-4" />
        Edit card
      </button>
    </>
  );
}

/** A completed run's summary: how many cards had each kind of change, the way to start a run
 * of the listed cards once a kind is chosen, the list narrowed to the kinds chosen and ordered
 * by mastery, gains or drops, one row per card, and the sheet of the card a row opens. Only a
 * kind some card had can be chosen, so the list never narrows to nothing; a `kind` param naming
 * a kind no card had is ignored. The chosen kinds, the order and the open card are the page's
 * `kind`, `order` and `card` URL params, so the page must render it under a router and keep
 * those params. The sheet's "Edit
 * card" opens the card's form, which returns to the page's full address. A run started here
 * opens its own page. */
export default function RunBreakdown({
  breakdown,
  runId,
}: {
  breakdown: RunBreakdownRead;
  runId: string;
}): ReactNode {
  const { params, setParams, changeView } = useViewParams();
  const location = useLocation();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const guard = useUserGuard();
  const titleId = useId();
  const rowRef = useRef<HTMLButtonElement | null>(null);
  const panelRef = useRef<HTMLDivElement>(null);
  const countsRef = useRef<HTMLDivElement>(null);
  const orderRef = useRef<HTMLDivElement>(null);
  const listRef = useRef<HTMLUListElement>(null);

  const counts = countChanges(breakdown.cards);
  const requested = params.getAll('kind');
  const chosen = CHANGE_KINDS.filter((kind) => requested.includes(kind) && counts[kind] > 0);
  const order = readOrder(params);

  const narrowed =
    chosen.length === 0
      ? breakdown.cards
      : breakdown.cards.filter((card) => chosen.includes(card.change));
  const cards = orderCards(narrowed, order);
  const openCard = breakdown.cards.find((card) => card.card_id === params.get('card'));

  const rerunThese = useMutation({
    mutationFn: () =>
      startChosenCards(
        runId,
        cards.map((card) => card.card_id),
      ),
    onSuccess: async (newRun) => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['practice', newRun.practice_id] }),
        queryClient.invalidateQueries({ queryKey: ['practices'] }),
      ]);
      navigate(`/runs/${newRun.id}`);
    },
  });

  const toggleKind = (kind: ChangeKind) => {
    rerunThese.reset();
    const next = new URLSearchParams(params);
    next.delete('kind');
    for (const other of CHANGE_KINDS) {
      if (chosen.includes(other) !== (other === kind)) next.append('kind', other);
    }
    changeView(next, { control: () => countsRef.current, listStart: () => listRef.current });
  };

  const chooseOrder = (key: OrderKey) => {
    const next = new URLSearchParams(params);
    if (key === 'mastery') next.delete('order');
    else next.set('order', key);
    changeView(next, { control: () => orderRef.current, listStart: () => listRef.current });
  };

  const open = (cardId: string, row: HTMLButtonElement) => {
    rowRef.current = row;
    const next = new URLSearchParams(params);
    next.set('card', cardId);
    setParams(next);
  };

  const close = () => {
    const next = new URLSearchParams(params);
    next.delete('card');
    setParams(next);
  };

  const editCard = (cardId: string) => {
    navigate({
      pathname: `/cards/${cardId}/edit`,
      search: returnAddressParams(location, 'cancelTo', 'returnTo').toString(),
    });
  };

  return (
    <div className="flex flex-col gap-3.5">
      <div ref={countsRef} role="group" className="flex flex-wrap gap-1.5 pb-0.5">
        {CHANGE_KINDS.map((kind) => {
          const pressed = chosen.includes(kind);
          const count = counts[kind];
          if (count === 0) {
            return (
              <span
                key={kind}
                role="img"
                aria-label={`0 ${CHANGE_WORDS[kind]}`}
                className="flex flex-1 flex-col items-center gap-1 outlined-ink rounded-field border-transparent! py-2 text-(--color-aside)"
              >
                <ChangeBadge kind={kind} />
                <span className="text-base font-medium">0</span>
              </span>
            );
          }
          return (
            <button
              key={kind}
              type="button"
              aria-pressed={pressed}
              aria-label={`${count} ${CHANGE_WORDS[kind]}`}
              onClick={() => toggleKind(kind)}
              className={`flex flex-1 flex-col items-center gap-1 rounded-field py-2 ${
                pressed ? BLOCK_PRESSED_CLASS : BLOCK_CLASS
              }`}
            >
              <ChangeBadge kind={kind} />
              <span className="text-base font-bold">{count}</span>
            </button>
          );
        })}
      </div>

      {chosen.length > 0 && (
        <button
          type="button"
          disabled={rerunThese.isPending}
          onClick={() => guard(() => rerunThese.mutate())}
          className="tappable-sm h-12 w-full shrink-0 rounded-2xl bg-(--color-surface) text-base font-semibold text-(--color-ink)"
        >
          Re-run these
        </button>
      )}
      {rerunThese.isError && (
        <p role="alert" className="-mt-1.5 text-sm leading-[1.35] font-medium text-(--color-wrong)">
          {failureSentence(rerunThese.error, 'Run not found.')}
        </p>
      )}

      <div
        ref={orderRef}
        role="radiogroup"
        aria-label="Order by"
        className="flex flex-wrap items-center gap-2"
      >
        <span className="mr-0.5 text-body font-medium text-(--color-aside)">Order by:</span>
        {ORDER_OPTIONS.map((option) => (
          <button
            key={option.key}
            type="button"
            role="radio"
            aria-checked={order === option.key}
            onClick={() => chooseOrder(option.key)}
            className={`h-9.5 rounded-full px-4 text-sm font-semibold ${
              order === option.key ? BLOCK_PRESSED_CLASS : BLOCK_CLASS
            }`}
          >
            {option.label}
          </button>
        ))}
      </div>

      {/* Drawn with no block when the run rated no card, so the list shows nothing, while a
          reveal still finds where the list starts. */}
      <ul
        ref={listRef}
        className={
          cards.length > 0
            ? 'tappable divide-y divide-(--color-line) overflow-hidden rounded-block bg-(--color-surface)'
            : undefined
        }
      >
        {cards.map((card) => (
          <li key={card.card_id}>
            <button
              type="button"
              onClick={(event) => open(card.card_id, event.currentTarget)}
              className="flex w-full items-center gap-3 py-2.75 pr-3 pl-4 text-left text-(--color-ink)"
            >
              <span className="line-clamp-2 min-w-0 flex-1 text-base font-semibold break-words">
                {cardTitle(card)}
              </span>
              <MasteryCircle readiness={card.readiness} size="summary" change={card.change} />
              <ChevronRight
                aria-hidden="true"
                strokeWidth={2.2}
                className="size-icon shrink-0 text-(--color-aside)"
              />
            </button>
          </li>
        ))}
      </ul>

      <BottomSheet
        open={openCard !== undefined}
        onClose={close}
        triggerRef={rowRef}
        panelRef={panelRef}
        ariaLabelledBy={titleId}
      >
        {openCard && (
          <CardSheetContent
            card={openCard}
            titleId={titleId}
            panelRef={panelRef}
            onEdit={() => editCard(openCard.card_id)}
          />
        )}
      </BottomSheet>
    </div>
  );
}
