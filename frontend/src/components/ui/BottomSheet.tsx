import {
  useContext,
  useEffect,
  useEffectEvent,
  useRef,
  type ReactNode,
  type RefObject,
} from 'react';
import * as Dialog from '@radix-ui/react-dialog';
import { GuestScrimContext } from 'src/lib/viewer';

type BottomSheetProps = {
  open: boolean;
  onClose: () => void;
  /** So focus returns to whatever opened the sheet on close — see SideDrawer's
   * triggerRef for why this is manual rather than Radix's own trigger tracking. */
  triggerRef: RefObject<HTMLButtonElement | null>;
  /** Set to the sheet's panel while the sheet is open. */
  panelRef?: RefObject<HTMLDivElement | null>;
  id?: string;
  ariaLabel?: string;
  ariaLabelledBy?: string;
  children: ReactNode;
};

/** The shell's bottom-sheet primitive: scrim, rounded-top panel, drag handle. Used by
 * AccountSheet and CreateSheet — anything anchored to the bottom edge with this shape
 * should build on this rather than repeating the Dialog wiring. The panel is never taller
 * than the room beneath the app's header: a child that scrolls gives up its height first, and
 * past that the panel scrolls. While the screen is dimmed for a guest over it, the sheet stays open
 * through a press outside it and through Escape, and closes on a press on "Log in". */
export default function BottomSheet({
  open,
  onClose,
  triggerRef,
  panelRef,
  id,
  ariaLabel,
  ariaLabelledBy,
  children,
}: BottomSheetProps) {
  const { dimmed, logIn } = useContext(GuestScrimContext);

  // Radix answers a press outside the sheet at the click that ends it, by when the press has
  // brought the screen back, so what the press was made on is noted as it begins.
  const pressBeganDimmed = useRef(false);
  const notePress = useEffectEvent((event: PointerEvent) => {
    pressBeganDimmed.current = dimmed;
    // Closed here and not at the click: a modal dialog still open by then would keep the click
    // from "Log in", and typing from the log-in dialog it opens (ADR 153).
    if (dimmed && logIn.current?.contains(event.target as Node)) onClose();
  });
  useEffect(() => {
    if (!open) return;
    const onPointerDown = (event: PointerEvent) => notePress(event);
    document.addEventListener('pointerdown', onPointerDown, true);
    return () => document.removeEventListener('pointerdown', onPointerDown, true);
  }, [open]);

  return (
    <Dialog.Root
      open={open}
      onOpenChange={(next) => {
        if (!next) onClose();
      }}
    >
      <Dialog.Portal>
        <Dialog.Overlay
          data-testid="scrim"
          className="fixed inset-0 z-20 dimming"
        />
        <Dialog.Content
          ref={panelRef}
          id={id}
          aria-label={ariaLabel}
          aria-labelledby={ariaLabelledBy}
          aria-modal="true"
          onCloseAutoFocus={(event) => {
            event.preventDefault();
            triggerRef.current?.focus();
          }}
          onPointerDownOutside={(event) => {
            if (pressBeganDimmed.current) event.preventDefault();
          }}
          onEscapeKeyDown={(event) => {
            if (dimmed) event.preventDefault();
          }}
          // The header is drawn above every sheet, so a panel taller than the room beneath it
          // would have its top covered.
          className="fixed inset-x-column bottom-0 z-30 flex max-h-[calc(100dvh-var(--app-header-height))] flex-col gap-4 overflow-y-auto rounded-t-block ruled-top bg-(--color-surface) p-4 pb-6 focus:outline-none"
        >
          <div
            aria-hidden="true"
            className="mx-auto h-1.5 w-10 rounded-full bg-(--color-line)"
          />
          {children}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
