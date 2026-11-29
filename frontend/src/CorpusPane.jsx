import { useEffect, useRef, useState } from 'react'
import { getCorpusDocument, searchCorpus } from './api'

// The office's reference documents, searched beside the answer. The pane opens
// on the driver's own question, so the guide that answers it is already listed.
// The document is what the operator reads and quotes; the generated search
// note underneath is only a finding aid.
export default function CorpusPane({ question, onInsert }) {
  const [text, setText] = useState(question)
  const [hits, setHits] = useState(null)
  const [searching, setSearching] = useState(false)
  const [searchError, setSearchError] = useState(null)
  const [document, setDocument] = useState(null)
  const [openId, setOpenId] = useState(null)
  const [documentError, setDocumentError] = useState(null)
  const [picked, setPicked] = useState(null)
  const initial = useRef(question)
  const reader = useRef(null)


  function run(query) {
    const wanted = query.trim().slice(0, 200)
    if (!wanted) {
      setHits(null)
      return
    }
    setSearching(true)
    setSearchError(null)
    setOpenId(null)
    searchCorpus(wanted, 5)
      .then((rows) => setHits(rows))
      .catch(() => {
        setHits(null)
        setSearchError('Search is unavailable. Try again in a moment.')
      })
      .finally(() => setSearching(false))
  }

  useEffect(() => {
    if (initial.current.trim()) run(initial.current)
    // Only the question the page opened with matters; later typing searches.
  }, [])

  function open(id) {
    setOpenId(id)
    setDocument(null)
    setDocumentError(null)
    setPicked(null)
    getCorpusDocument(id)
      .then(setDocument)
      .catch(() => setDocumentError('Could not open this document.'))
  }

  // A selected passage offers a one-click hand-off to the answer box. The tooltip
  // follows the selection, not the mouse, and clicking it keeps the selection.
  function noteSelection() {
    const selection = window.getSelection()
    const holder = reader.current
    if (!onInsert || !holder || !selection || selection.isCollapsed) {
      setPicked(null)
      return
    }
    const range = selection.getRangeAt(0)
    if (!holder.contains(range.commonAncestorContainer)) {
      setPicked(null)
      return
    }
    const passage = selection.toString().trim()
    if (!passage) {
      setPicked(null)
      return
    }
    const box = range.getBoundingClientRect()
    if (!box.width && !box.height) {
      setPicked(null)
      return
    }
    const top = box.top > 56 ? box.top - 34 : box.bottom + 8
    const left = Math.max(8, Math.min(box.left, window.innerWidth - 168))
    setPicked({ passage, top, left })
  }

  function pasteIntoAnswer() {
    if (!picked) return
    onInsert(picked.passage)
    window.getSelection()?.removeAllRanges()
    setPicked(null)
    // The caret lands after the pasted passage, ready to keep writing.
    const answer = window.document.getElementById('notify-message')
    if (answer) {
      answer.focus()
      answer.setSelectionRange(answer.value.length, answer.value.length)
    }
  }

  return (
    <aside
      className="corpus-pane"
      onMouseDown={(event) => {
        if (!event.target.closest('.corpus-pick')) setPicked(null)
      }}
    >
      <h2>Find a guide</h2>
      <p className="hint">
        The office's reference documents. The document is the rule.
      </p>

      <div className="corpus-search">
        <input
          type="search"
          value={text}
          placeholder="Search the guides"
          aria-label="Search the reference documents"
          onChange={(event) => setText(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter') {
              event.preventDefault()
              run(text)
            }
          }}
        />
        <button
          type="button"
          className="ghost"
          onClick={() => run(text)}
          disabled={searching}
        >
          {searching ? 'Searching…' : 'Find'}
        </button>
      </div>

      {searchError && <p role="alert">{searchError}</p>}

      <div
        className="corpus-body"
        onMouseUp={noteSelection}
        onScroll={() => setPicked(null)}
      >
        {openId !== null ? (
          <div className="corpus-doc">
            <button
              type="button"
              className="corpus-back"
              onClick={() => {
                setOpenId(null)
                setDocument(null)
                setPicked(null)
              }}
            >
              ← Results
            </button>

            {!document && !documentError && <p className="hint">Opening…</p>}
            {documentError && <p role="alert">{documentError}</p>}

            {document && (
              <>
                <h3>{document.name}</h3>
                <div className="corpus-text" ref={reader}>
                  {document.corpus
                    .split(/\n{2,}/)
                    .filter((part) => part.trim())
                    .map((part, index) => (
                      <p key={index}>{part.trim()}</p>
                    ))}
                </div>

                {(document.summary ||
                  document.keywords.length > 0 ||
                  document.questions.length > 0) && (
                  <details className="corpus-note">
                    <summary>Search note (generated, not policy)</summary>
                    {document.summary && <p>{document.summary}</p>}
                    {document.keywords.length > 0 && (
                      <p className="corpus-keywords">
                        {document.keywords.join(' · ')}
                      </p>
                    )}
                    {document.questions.length > 0 && (
                      <ul>
                        {document.questions.map((item) => (
                          <li key={item}>{item}</li>
                        ))}
                      </ul>
                    )}
                  </details>
                )}
              </>
            )}
          </div>
        ) : (
          <>
            {hits === null && !searching && !searchError && (
              <p className="hint">
                Search for the guide that answers the question.
              </p>
            )}
            {hits !== null && hits.length === 0 && (
              <p className="hint">No matching guide.</p>
            )}

            {hits !== null && hits.length > 0 && (
              <ul className="corpus-hits">
                {hits.map((hit) => (
                  <li key={hit.id}>
                    <button
                      type="button"
                      className="corpus-hit"
                      onClick={() => open(hit.id)}
                    >
                      <strong>{hit.name}</strong>
                      <small>{hit.snippet}</small>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </>
        )}
      </div>

      {picked && (
        <button
          type="button"
          className="corpus-pick"
          style={{ top: `${picked.top}px`, left: `${picked.left}px` }}
          onMouseDown={(event) => event.preventDefault()}
          onClick={pasteIntoAnswer}
        >
          Paste into answer
        </button>
      )}
    </aside>
  )
}
