// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest';
import { useRef } from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { mockSignedIn, mockSignedOut } from 'src/test/mocks/clerk';
import ConnectSheet from 'src/components/settings/ConnectSheet';
import { GuestScrimContext } from 'src/lib/viewer';

const ADDRESS = 'https://flashy.test/mcp';

function Harness({ open = true, address }: { open?: boolean; address: string | undefined }) {
  const triggerRef = useRef<HTMLButtonElement>(null);
  return (
    <>
      <button ref={triggerRef} type="button">
        opener
      </button>
      <ConnectSheet open={open} onClose={() => {}} triggerRef={triggerRef} address={address} />
    </>
  );
}

/** Gives the browser a clipboard whose writes `writeText` answers, or none at all. */
function stubClipboard(writeText?: (text: string) => Promise<void>) {
  Object.defineProperty(navigator, 'clipboard', {
    configurable: true,
    value: writeText && { writeText },
  });
}

const addressBox = () => screen.getByRole<HTMLTextAreaElement>('textbox');
const selected = () =>
  addressBox().value.slice(addressBox().selectionStart, addressBox().selectionEnd);
/** Presses the button and waits for what the clipboard answers. */
const press = (name: string) =>
  act(async () => {
    fireEvent.click(screen.getByRole('button', { name }));
  });

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllEnvs();
  mockSignedIn();
  Reflect.deleteProperty(navigator, 'clipboard');
});

describe('ConnectSheet', () => {
  it('holds the heading, the address, "Copy", the two steps and the two links, in that order', () => {
    render(<Harness address={ADDRESS} />);

    const sheet = screen.getByRole('dialog', { name: 'Connect an assistant' });
    const held = [...sheet.querySelectorAll('h2, textarea, button, li, p')].map((element) =>
      element instanceof HTMLTextAreaElement ? element.value : element.textContent,
    );
    expect(held).toEqual([
      'Connect an assistant',
      ADDRESS,
      'Copy',
      '1.In the AI assistant of your choice, add Flashy with this address.',
      '2.Log in to Flashy and approve.',
      'Where to add it:ClaudeChatGPT',
    ]);
  });

  it('opens on "Copy", with the address in a box that cannot be changed', () => {
    render(<Harness address={ADDRESS} />);

    expect(addressBox()).toHaveValue(ADDRESS);
    expect(addressBox()).toHaveAttribute('readonly');
    expect(screen.getByRole('button', { name: 'Copy' })).toHaveFocus();
  });

  it('copies the address, reads "Copied ✓" for two seconds and then "Copy" again', async () => {
    vi.useFakeTimers();
    const writeText = vi.fn(() => Promise.resolve());
    stubClipboard(writeText);
    render(<Harness address={ADDRESS} />);

    await press('Copy');
    expect(writeText.mock.calls).toEqual([[ADDRESS]]);
    expect(screen.getByRole('button', { name: 'Copied ✓' })).toBeInTheDocument();

    act(() => vi.advanceTimersByTime(1999));
    expect(screen.getByRole('button', { name: 'Copied ✓' })).toBeInTheDocument();
    act(() => vi.advanceTimersByTime(1));
    expect(screen.getByRole('button', { name: 'Copy' })).toBeInTheDocument();
  });

  it('reads "Copy" when it is opened again', async () => {
    stubClipboard(() => Promise.resolve());
    const { rerender } = render(<Harness address={ADDRESS} />);
    await press('Copy');

    rerender(<Harness open={false} address={ADDRESS} />);
    rerender(<Harness address={ADDRESS} />);

    expect(screen.getByRole('button', { name: 'Copy' })).toBeInTheDocument();
  });

  it.each([
    ['refuses the copy', () => Promise.reject(new DOMException('', 'NotAllowedError'))],
    ['has no clipboard to give', undefined],
  ])(
    'keeps reading "Copy" and selects the address when the browser %s',
    async (_, writeText?: () => Promise<void>) => {
      stubClipboard(writeText);
      render(<Harness address={ADDRESS} />);
      expect(selected()).toBe('');

      await press('Copy');

      expect(screen.getByRole('button', { name: 'Copy' })).toBeInTheDocument();
      expect(selected()).toBe(ADDRESS);
      expect(addressBox()).toHaveFocus();
    },
  );

  it('has an empty box and a "Copy" that does nothing until the address has loaded', async () => {
    const writeText = vi.fn(() => Promise.resolve());
    stubClipboard(writeText);
    render(<Harness address={undefined} />);
    expect(addressBox()).toHaveValue('');

    await press('Copy');

    expect(writeText).not.toHaveBeenCalled();
    expect(screen.getByRole('button', { name: 'Copy' })).toHaveFocus();
  });

  it("links each assistant to its maker's help page, in a new tab that is not told where from", () => {
    render(<Harness address={ADDRESS} />);

    const links = screen.getAllByRole('link');
    expect(
      links.map((link) => [
        link.textContent,
        link.getAttribute('href'),
        link.getAttribute('target'),
        link.getAttribute('rel'),
      ]),
    ).toEqual([
      ['Claude', 'https://support.claude.com/en/articles/11175166', '_blank', 'noreferrer'],
      ['ChatGPT', 'https://help.openai.com/en/articles/12584461', '_blank', 'noreferrer'],
    ]);
  });

  it('shows a guest the same greyed, where a press or Enter on each control dims the screen and does nothing else', async () => {
    vi.stubEnv('VITE_DEV_AUTH', '');
    mockSignedOut();
    const user = userEvent.setup();
    const writeText = vi.fn(() => Promise.resolve());
    stubClipboard(writeText);
    const openPage = vi.spyOn(window, 'open').mockReturnValue(null);
    const dimScreen = vi.fn();
    render(
      <GuestScrimContext.Provider value={{ dimmed: false, dimScreen, logIn: { current: null } }}>
        <Harness address={ADDRESS} />
      </GuestScrimContext.Provider>,
    );
    const sheet = screen.getByRole('dialog', { name: 'Connect an assistant' });
    const buttons = ['Copy', 'Claude', 'ChatGPT'].map((name) =>
      screen.getByRole('button', { name }),
    );

    expect(sheet.querySelectorAll(':disabled')).toHaveLength(0);
    expect(screen.queryByRole('link')).not.toBeInTheDocument();
    expect(addressBox()).toHaveValue(ADDRESS);
    expect(addressBox()).toHaveAttribute('readonly');
    expect(addressBox().parentElement).toHaveClass('text-(--color-aside)');
    for (const button of buttons) expect(button).toHaveAttribute('aria-disabled', 'true');
    expect(buttons[0]).toHaveFocus();

    let dimmed = 0;
    for (const control of [addressBox(), ...buttons]) {
      await user.click(control);
      expect(dimScreen).toHaveBeenCalledTimes((dimmed += 1));
      for (const key of ['{Enter}', ' ']) {
        control.focus();
        await user.keyboard(key);
        expect(dimScreen).toHaveBeenCalledTimes((dimmed += 1));
      }
    }
    await user.click(screen.getByText(/^In the AI assistant of your choice/));
    expect(dimScreen).toHaveBeenCalledTimes(dimmed);

    expect(writeText).not.toHaveBeenCalled();
    expect(openPage).not.toHaveBeenCalled();
    expect(buttons[0]).toHaveTextContent(/^Copy$/);
    expect(selected()).toBe('');
  });
});
