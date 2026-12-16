import { useEffect, useId, useRef, useState, type ReactNode, type RefObject } from 'react';
import { ArrowUpRight } from 'lucide-react';
import BottomSheet from 'src/components/ui/BottomSheet';

/** The assistants the sheet names, in order, each with its maker's own page on adding a service by
 * its address. */
const HELP_PAGES = [
  { assistant: 'Claude', href: 'https://support.claude.com/en/articles/11175166' },
  { assistant: 'ChatGPT', href: 'https://help.openai.com/en/articles/12584461' },
];

const ADDRESS_TEXT_CLASS = 'col-start-1 row-start-1 px-3.5 py-2.75 wrap-anywhere whitespace-pre-wrap';

type ConnectSheetProps = {
  open: boolean;
  onClose: () => void;
  triggerRef: RefObject<HTMLButtonElement | null>;
  /** Flashy's address, from `AssistantsRead`; undefined until it has loaded. */
  address: string | undefined;
};

/** The sheet that shows how to connect an AI assistant: Flashy's address with a button that copies
 * it, the two steps, and where each named assistant's help page is. */
export default function ConnectSheet({
  open,
  onClose,
  triggerRef,
  address,
}: ConnectSheetProps): ReactNode {
  const titleId = useId();

  return (
    <BottomSheet open={open} onClose={onClose} triggerRef={triggerRef} ariaLabelledBy={titleId}>
      <h2 id={titleId} className="text-body font-medium text-(--color-aside)">
        Connect an assistant
      </h2>
      <HowToConnect address={address} />
    </BottomSheet>
  );
}

/** What the sheet holds under its heading. It is drawn only while the sheet is open, so a sheet
 * opened again reads "Copy". */
function HowToConnect({ address }: { address: string | undefined }): ReactNode {
  const addressRef = useRef<HTMLTextAreaElement>(null);
  const firstStepId = useId();

  const [copied, setCopied] = useState(false);
  useEffect(() => {
    if (!copied) return;
    const timer = setTimeout(() => setCopied(false), 2000);
    return () => clearTimeout(timer);
  }, [copied]);

  const copy = async () => {
    if (address === undefined) return;
    try {
      // A page not served over HTTPS has no `navigator.clipboard`, which throws here as a refusal
      // does.
      await navigator.clipboard.writeText(address);
      setCopied(true);
    } catch {
      setCopied(false);
      addressRef.current?.focus();
      addressRef.current?.select();
    }
  };

  return (
    <>
      {/* The box keeps at least a width worth reading, so "Copy" drops beneath it where the two no
          longer fit side by side. */}
      <div className="-mt-2 flex flex-wrap items-center gap-2.5">
        <div className="grid min-h-field min-w-0 grow basis-44 grid-cols-1 rounded-field bg-(--color-ground) text-base text-(--color-ink)">
          {/* A textarea does not grow with its words, so the same words, unseen, make the box as
              tall as its lines. */}
          <span aria-hidden="true" className={`invisible ${ADDRESS_TEXT_CLASS}`}>
            {address}
          </span>
          <textarea
            ref={addressRef}
            readOnly
            rows={1}
            aria-labelledby={firstStepId}
            value={address ?? ''}
            className={`h-full w-full resize-none overflow-hidden rounded-field ${ADDRESS_TEXT_CLASS}`}
          />
        </div>
        <button
          type="button"
          // The sheet opens on its one act, and not with the address outlined as a field to fill.
          autoFocus
          onClick={() => void copy()}
          className="tappable-sm h-11 shrink-0 rounded-full bg-(--color-main-action) px-3.5 text-sm font-semibold text-(--color-ink)"
        >
          {copied ? 'Copied ✓' : 'Copy'}
        </button>
      </div>

      <ol className="flex flex-col gap-2 text-body leading-5.5 text-(--color-ink)">
        <li className="flex items-baseline gap-2.5">
          <span className="w-4 shrink-0 font-semibold">1.</span>
          <span id={firstStepId} className="min-w-0 flex-1">
            In the AI assistant of your choice, add Flashy with this address.
          </span>
        </li>
        <li className="flex items-baseline gap-2.5">
          <span className="w-4 shrink-0 font-semibold">2.</span>
          <span className="min-w-0 flex-1">Log in to Flashy and approve.</span>
        </li>
      </ol>

      <p className="flex flex-wrap items-center gap-2 text-body leading-5.5 text-(--color-ink)">
        <span>Where to add it:</span>
        {HELP_PAGES.map(({ assistant, href }) => (
          <a
            key={assistant}
            href={href}
            target="_blank"
            rel="noreferrer"
            className="tappable-sm flex h-9 shrink-0 items-center gap-1.5 rounded-full bg-(--color-surface) px-3.5 text-sm font-semibold"
          >
            {assistant}
            <ArrowUpRight aria-hidden="true" strokeWidth={2.4} className="h-3.5 w-3.5 shrink-0" />
          </a>
        ))}
      </p>
    </>
  );
}
