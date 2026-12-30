import { useRef, useState, useEffect } from 'react'
import {
  BookOpen,
  LayoutDashboard,
  FileText,
  BrainCircuit,
  MessageCircle,
  ClipboardList,
  Settings,
  Bell,
  ChevronDown,
  UploadCloud,
  Sparkles,
  FileUp,
  Clock3,
  ArrowUpRight,
  CheckCircle2,
  Menu,
  X,
  File,
  Zap,
  LoaderCircle,
  AlertCircle,
  Languages,
  Send,
  RefreshCw,
} from 'lucide-react'

import './App.css'

const API_URL = 'https://torohaysoratra-ai.go.altare.global'

const navigation = [
  { label: 'Tableau de bord', icon: LayoutDashboard },
  { label: 'Mes documents', icon: FileText },
  { label: 'Résumé intelligent', icon: BrainCircuit },
  { label: 'Assistant IA', icon: MessageCircle },
  { label: 'Générateur de QCM', icon: ClipboardList },
]

const features = [
  {
    title: 'Résumé intelligent',
    description: 'Obtenez rapidement les idées essentielles de vos documents.',
    icon: BrainCircuit,
    color: 'purple',
  },
  {
    title: 'Assistant IA',
    description: 'Posez vos questions et obtenez des réponses à partir du document.',
    icon: MessageCircle,
    color: 'blue',
  },
  {
    title: 'Générateur de QCM',
    description: 'Transformez vos documents en exercices pour tester vos connaissances.',
    icon: ClipboardList,
    color: 'orange',
  },
]

function App() {
  const fileInputRef = useRef(null)

  const [activePage, setActivePage] = useState('Tableau de bord')
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  // Connexion API
  const [apiStatus, setApiStatus] = useState('checking')

  // Document courant
  const [selectedFile, setSelectedFile] = useState(null)
  const [uploadResult, setUploadResult] = useState(null)

  // Importation
  const [uploading, setUploading] = useState(false)
  const [uploadError, setUploadError] = useState('')

  // Résumé
  const [summary, setSummary] = useState(null)
  const [summarizing, setSummarizing] = useState(false)
  const [summaryError, setSummaryError] = useState('')

  // Assistant IA
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState(null)
  const [asking, setAsking] = useState(false)
  const [questionError, setQuestionError] = useState('')
  const [questionCount, setQuestionCount] = useState(0)

  // QCM
  const [quiz, setQuiz] = useState([])
  const [quizLoading, setQuizLoading] = useState(false)
  const [quizError, setQuizError] = useState('')
  const [numQuestions, setNumQuestions] = useState(5)
  const [selectedAnswers, setSelectedAnswers] = useState({})

  // Statistiques
  const [summaryCount, setSummaryCount] = useState(0)

  // --------------------------------------------------
  // CONNEXION API
  // --------------------------------------------------

  useEffect(() => {
    const checkApi = async () => {
      try {
        const response = await fetch(`${API_URL}/health`)

        if (!response.ok) {
          throw new Error('API indisponible')
        }

        setApiStatus('online')
      } catch {
        setApiStatus('offline')
      }
    }

    checkApi()
  }, [])

  // --------------------------------------------------
  // FONCTION COMMUNE POUR LES REQUÊTES JSON
  // --------------------------------------------------

  const postJson = async (endpoint, body) => {
    const response = await fetch(`${API_URL}${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    })

    const responseText = await response.text()

    let data

    try {
      data = responseText ? JSON.parse(responseText) : {}
    } catch {
      throw new Error('Le serveur a retourné une réponse invalide.')
    }

    if (!response.ok) {
      throw new Error(
        data.detail || `Erreur serveur (${response.status}).`
      )
    }

    return data
  }

  // --------------------------------------------------
  // SÉLECTION DU DOCUMENT
  // --------------------------------------------------

  const validateFile = (file) => {
    if (!file) return false

    const extension = file.name.split('.').pop().toLowerCase()

    if (!['pdf', 'txt'].includes(extension)) {
      setUploadError('Veuillez sélectionner un fichier PDF ou TXT.')
      return false
    }

    if (file.size > 10 * 1024 * 1024) {
      setUploadError('Le fichier ne doit pas dépasser 10 Mo.')
      return false
    }

    setUploadError('')
    return true
  }

  const handleFileChange = async (event) => {
    const file = event.target.files?.[0]

    event.target.value = ''

    if (!file || !validateFile(file)) return

    setSelectedFile(file)

    await handleUpload(file)
  }

  const openFileSelector = () => {
    if (!uploading) {
      fileInputRef.current?.click()
    }
  }

  // --------------------------------------------------
  // IMPORTATION DU DOCUMENT
  // --------------------------------------------------

  const handleUpload = async (file) => {
    if (!file || uploading) return

    setUploading(true)
    setUploadError('')

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch(`${API_URL}/documents/upload`, {
        method: 'POST',
        body: formData,
      })

      const responseText = await response.text()

      let data

      try {
        data = responseText ? JSON.parse(responseText) : {}
      } catch {
        throw new Error('Réponse invalide du serveur.')
      }

      if (!response.ok) {
        throw new Error(
          data.detail || "Erreur lors de l'importation du document."
        )
      }

      if (!data.text || !data.text.trim()) {
        throw new Error(
          'Aucun texte exploitable n’a été extrait du document.'
        )
      }

      // Le nouveau document devient le document courant
      // uniquement après une importation réussie.
      setUploadResult(data)

      // Réinitialisation des résultats de l'ancien document.
      setSummary(null)
      setSummaryError('')

      setAnswer(null)
      setQuestionError('')
      setQuestion('')
      setQuestionCount(0)

      setQuiz([])
      setQuizError('')
      setSelectedAnswers({})

      setApiStatus('online')

    } catch (error) {
      setUploadError(
        error.message || 'Impossible de contacter le serveur Altare.'
      )
    } finally {
      setUploading(false)
    }
  }

  // --------------------------------------------------
  // GÉNÉRATION DU RÉSUMÉ
  // --------------------------------------------------

  const handleSummarize = async () => {
    if (!uploadResult?.text) return

    setSummarizing(true)
    setSummaryError('')
    setSummary(null)

    try {
      const data = await postJson('/documents/summarize', {
        text: uploadResult.text,
      })

      setSummary(data)
      setSummaryCount((count) => count + 1)

    } catch (error) {
      setSummaryError(error.message)
    } finally {
      setSummarizing(false)
    }
  }

  // --------------------------------------------------
  // POSER UNE QUESTION
  // --------------------------------------------------

  const handleAskQuestion = async (event) => {
    event.preventDefault()

    if (!uploadResult?.text || !question.trim() || asking) return

    setAsking(true)
    setQuestionError('')
    setAnswer(null)

    try {
      const data = await postJson('/documents/ask', {
        text: uploadResult.text,
        question: question.trim(),
        top_k: 3,
      })

      setAnswer(data)
      setQuestionCount((count) => count + 1)

    } catch (error) {
      setQuestionError(error.message)
    } finally {
      setAsking(false)
    }
  }

  // --------------------------------------------------
  // GÉNÉRER UN QCM
  // --------------------------------------------------

  const handleGenerateQuiz = async () => {
    if (!uploadResult?.text || quizLoading) return

    setQuizLoading(true)
    setQuizError('')
    setQuiz([])
    setSelectedAnswers({})

    try {
      const data = await postJson('/documents/quiz', {
        text: uploadResult.text,
        num_questions: Number(numQuestions),
      })

      setQuiz(data.quiz || [])

      if (!data.quiz || data.quiz.length === 0) {
        setQuizError(
          'Aucune question n’a pu être générée. Le document ne contient peut-être pas assez d’informations exploitables.'
        )
      }

    } catch (error) {
      setQuizError(error.message)
    } finally {
      setQuizLoading(false)
    }
  }

  // --------------------------------------------------
  // NAVIGATION
  // --------------------------------------------------

  const handleNavigation = (label) => {
    setActivePage(label)
    setMobileMenuOpen(false)
  }

  // --------------------------------------------------
  // VÉRIFICATION DU DOCUMENT
  // --------------------------------------------------

  const requireDocument = () => {
    if (!uploadResult?.text) {
      return (
        <div className="empty-state">
          <div className="empty-icon">
            <File size={29} />
          </div>

          <h3>Aucun document importé</h3>

          <p>
            Importez d’abord un document PDF ou TXT pour utiliser cette fonctionnalité.
          </p>

          <button
            className="empty-upload-button"
            onClick={() => handleNavigation('Tableau de bord')}
          >
            <UploadCloud size={17} />
            Importer un document
          </button>
        </div>
      )
    }

    return null
  }

  // --------------------------------------------------
  // AFFICHAGE DU CONTENU PRINCIPAL
  // --------------------------------------------------

  const renderDashboard = () => (
    <>
      {/* ACCUEIL */}
      <section className="welcome-section">
        <div>
          <div className="welcome-tag">
            <Sparkles size={15} />
            <span>VOTRE ASSISTANT DOCUMENTAIRE IA</span>
          </div>

          <h1>
            Donnez vie à vos <span>documents.</span>
          </h1>

          <p>
            Analysez vos documents, découvrez les informations importantes
            et apprenez plus intelligemment grâce à l'intelligence artificielle.
          </p>
        </div>

        <div className="welcome-decoration">
          <div className="decoration-circle circle-one"></div>
          <div className="decoration-circle circle-two"></div>
          <BookOpen size={65} strokeWidth={1.3} />
          <Sparkles className="decoration-sparkle" size={24} />
        </div>
      </section>

      {/* STATISTIQUES */}
      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon purple">
            <FileText size={21} />
          </div>

          <div className="stat-information">
            <span>Documents traités</span>
            <strong>{uploadResult ? 1 : 0}</strong>
            <small>Document courant</small>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon blue">
            <BrainCircuit size={21} />
          </div>

          <div className="stat-information">
            <span>Résumés générés</span>
            <strong>{summaryCount}</strong>
            <small>Synthèses intelligentes</small>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon orange">
            <MessageCircle size={21} />
          </div>

          <div className="stat-information">
            <span>Questions posées</span>
            <strong>{questionCount}</strong>
            <small>Interactions avec l'IA</small>
          </div>
        </div>
      </section>

      {/* IMPORTATION */}
      <section className="upload-section">
        <div className="section-heading">
          <div>
            <h2>Commencer avec un document</h2>
            <p>Importez un fichier pour commencer votre analyse.</p>
          </div>

          <span className="supported-formats">
            PDF et TXT uniquement
          </span>
        </div>

        <div
          className="upload-card"
          onClick={openFileSelector}
          onDragOver={(event) => event.preventDefault()}
          onDrop={async (event) => {
            event.preventDefault()

            const file = event.dataTransfer.files?.[0]

            if (!file || uploading || !validateFile(file)) return

            setSelectedFile(file)
            await handleUpload(file)
          }}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.txt,application/pdf,text/plain"
            hidden
            onChange={handleFileChange}
          />

          <div className="upload-icon">
            {uploading ? (
              <LoaderCircle size={29} className="spin" />
            ) : selectedFile ? (
              <CheckCircle2 size={29} />
            ) : (
              <UploadCloud size={29} />
            )}
          </div>

          <div className="upload-text">
            <h3>
              {selectedFile
                ? selectedFile.name
                : 'Déposez votre document ici'}
            </h3>

            <p>
              {uploading
                ? 'Envoi du document vers le serveur Altare...'
                : selectedFile
                  ? 'Document sélectionné. Prêt pour l’importation.'
                  : 'Glissez-déposez votre fichier ou parcourez votre ordinateur.'}
            </p>
          </div>

          <button
            className="upload-button"
            disabled={uploading}
            onClick={(event) => {
              event.stopPropagation()
              openFileSelector()
            }}
          >
            {uploading ? (
              <LoaderCircle size={17} className="spin" />
            ) : (
              <RefreshCw size={17} />
            )}

            {uploading
              ? 'Importation en cours...'
              : uploadResult
                ? 'Changer de document'
                : 'Choisir un fichier'}
          </button>
        </div>

        <div className="upload-note">
          <CheckCircle2 size={15} />
          <span>Formats acceptés : PDF et TXT · Taille maximale : 10 Mo</span>
        </div>

        {uploadError && (
          <div className="api-message error-message">
            <AlertCircle size={19} />
            <span>{uploadError}</span>
          </div>
        )}

        {uploadResult && (
          <div className="upload-result">
            <div className="result-heading">
              <CheckCircle2 size={21} />
              <h3>Document importé avec succès !</h3>
            </div>

            <div className="result-information">
              <div>
                <span>Nom du document</span>
                <strong>{uploadResult.filename}</strong>
              </div>

              <div>
                <span>Langue détectée</span>
                <strong>
                  <Languages size={15} />
                  {uploadResult.language?.name || 'Non détectée'}
                  {' '}({uploadResult.language?.code || 'N/A'})
                </strong>
              </div>

              <div>
                <span>Nombre de mots</span>
                <strong>{uploadResult.word_count}</strong>
              </div>

              <div>
                <span>Nombre de caractères</span>
                <strong>{uploadResult.character_count}</strong>
              </div>
            </div>

            <div className="extracted-text">
              <h4>Texte extrait du document</h4>
              <p>{uploadResult.text}</p>
            </div>

            <div className="document-actions">
              <button
                className="feature-action"
                onClick={() => handleNavigation('Résumé intelligent')}
              >
                <BrainCircuit size={17} />
                Résumer
              </button>

              <button
                className="feature-action"
                onClick={() => handleNavigation('Assistant IA')}
              >
                <MessageCircle size={17} />
                Poser une question
              </button>

              <button
                className="feature-action"
                onClick={() => handleNavigation('Générateur de QCM')}
              >
                <ClipboardList size={17} />
                Générer un QCM
              </button>
            </div>
          </div>
        )}
      </section>

      {/* FONCTIONNALITÉS */}
      <section className="features-section">
        <div className="section-heading">
          <div>
            <h2>Explorez les fonctionnalités IA</h2>
            <p>Choisissez ce que vous souhaitez faire avec votre document.</p>
          </div>

          <span className="section-badge">
            <Zap size={14} />
            Intelligence artificielle
          </span>
        </div>

        <div className="features-grid">
          {features.map((feature) => {
            const Icon = feature.icon

            return (
              <article className="feature-card" key={feature.title}>
                <div className={`feature-icon ${feature.color}`}>
                  <Icon size={23} />
                </div>

                <h3>{feature.title}</h3>
                <p>{feature.description}</p>

                <button
                  className="feature-action"
                  onClick={() => handleNavigation(feature.title)}
                >
                  {feature.title === 'Résumé intelligent'
                    ? 'Créer un résumé'
                    : feature.title === 'Assistant IA'
                      ? 'Poser une question'
                      : 'Générer un QCM'}

                  <ArrowUpRight size={16} />
                </button>
              </article>
            )
          })}
        </div>
      </section>
    </>
  )

  // --------------------------------------------------
  // PAGE MES DOCUMENTS
  // --------------------------------------------------

  const renderDocuments = () => (
    <section className="tool-section">
      <div className="section-heading">
        <div>
          <h2>Mon document courant</h2>
          <p>Consultez les informations du document importé.</p>
        </div>
      </div>

      {uploadResult ? (
        <div className="upload-result">
          <div className="result-heading">
            <FileText size={21} />
            <h3>{uploadResult.filename}</h3>
          </div>

          <div className="result-information">
            <div>
              <span>Langue</span>
              <strong>{uploadResult.language?.name}</strong>
            </div>

            <div>
              <span>Mots</span>
              <strong>{uploadResult.word_count}</strong>
            </div>

            <div>
              <span>Caractères</span>
              <strong>{uploadResult.character_count}</strong>
            </div>
          </div>

          <div className="extracted-text">
            <h4>Contenu extrait</h4>
            <p>{uploadResult.text}</p>
          </div>

          <div className="document-actions">
            <button
              className="feature-action"
              onClick={() => handleNavigation('Résumé intelligent')}
            >
              Résumé
              <ArrowUpRight size={16} />
            </button>

            <button
              className="feature-action"
              onClick={() => handleNavigation('Assistant IA')}
            >
              Assistant IA
              <ArrowUpRight size={16} />
            </button>

            <button
              className="feature-action"
              onClick={() => handleNavigation('Générateur de QCM')}
            >
              QCM
              <ArrowUpRight size={16} />
            </button>
          </div>
        </div>
      ) : (
        requireDocument()
      )}
    </section>
  )

  // --------------------------------------------------
  // PAGE RÉSUMÉ
  // --------------------------------------------------

  const renderSummary = () => (
    <section className="tool-section">
      <div className="section-heading">
        <div>
          <h2>Résumé intelligent</h2>
          <p>
            Générez une synthèse du document actuellement importé.
          </p>
        </div>
      </div>

      {requireDocument() || (
        <>
          <div className="active-document">
            <FileText size={19} />
            <div>
              <strong>{uploadResult.filename}</strong>
              <span>{uploadResult.word_count} mots · Document courant</span>
            </div>
          </div>

          <button
            className="primary-action"
            onClick={handleSummarize}
            disabled={summarizing}
          >
            {summarizing ? (
              <LoaderCircle size={18} className="spin" />
            ) : (
              <BrainCircuit size={18} />
            )}

            {summarizing ? 'Génération en cours...' : 'Générer le résumé'}
          </button>

          {summaryError && (
            <div className="api-message error-message">
              <AlertCircle size={19} />
              <span>{summaryError}</span>
            </div>
          )}

          {summary && (
            <div className="result-panel">
              <div className="result-heading">
                <CheckCircle2 size={21} />
                <h3>Résumé généré avec succès</h3>
              </div>

              <div className="result-information">
                <div>
                  <span>Langue</span>
                  <strong>{summary.language?.name}</strong>
                </div>

                <div>
                  <span>Mots du document</span>
                  <strong>{summary.original_word_count}</strong>
                </div>

                <div>
                  <span>Mots du résumé</span>
                  <strong>{summary.summary_word_count}</strong>
                </div>
              </div>

              <div className="extracted-text">
                <h4>Synthèse du document</h4>
                <p>{summary.summary}</p>
              </div>

              <button
                className="secondary-action"
                onClick={handleSummarize}
                disabled={summarizing}
              >
                <RefreshCw size={16} />
                Régénérer le résumé
              </button>
            </div>
          )}
        </>
      )}
    </section>
  )

  // --------------------------------------------------
  // PAGE ASSISTANT IA
  // --------------------------------------------------

  const renderAssistant = () => (
    <section className="tool-section">
      <div className="section-heading">
        <div>
          <h2>Assistant documentaire IA</h2>
          <p>
            Posez des questions sur le contenu de votre document.
          </p>
        </div>
      </div>

      {requireDocument() || (
        <>
          <div className="active-document">
            <FileText size={19} />
            <div>
              <strong>{uploadResult.filename}</strong>
              <span>Document utilisé pour les réponses</span>
            </div>
          </div>

          <form className="question-form" onSubmit={handleAskQuestion}>
            <label htmlFor="question-input">
              Votre question
            </label>

            <textarea
              id="question-input"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Exemple : Quelles sont les idées principales de ce document ?"
              rows={4}
              required
            />

            <button
              type="submit"
              className="primary-action"
              disabled={asking || !question.trim()}
            >
              {asking ? (
                <LoaderCircle size={18} className="spin" />
              ) : (
                <Send size={18} />
              )}

              {asking ? 'Recherche en cours...' : 'Envoyer la question'}
            </button>
          </form>

          {questionError && (
            <div className="api-message error-message">
              <AlertCircle size={19} />
              <span>{questionError}</span>
            </div>
          )}

          {answer && (
            <div className="result-panel">
              <div className="result-heading">
                <MessageCircle size={21} />
                <h3>Réponse de l'assistant</h3>
              </div>

              <div className="question-display">
                <strong>Votre question</strong>
                <p>{answer.question}</p>
              </div>

              <div className="answer-display">
                <strong>
                  <Sparkles size={17} />
                  Réponse
                </strong>
                <p>{answer.answer}</p>
              </div>
            </div>
          )}
        </>
      )}
    </section>
  )

  // --------------------------------------------------
  // PAGE GÉNÉRATEUR DE QCM
  // --------------------------------------------------

  const renderQuiz = () => (
    <section className="tool-section">
      <div className="section-heading">
        <div>
          <h2>Générateur de QCM</h2>
          <p>
            Créez automatiquement des questions à choix multiples à partir de votre document.
          </p>
        </div>
      </div>

      {requireDocument() || (
        <>
          <div className="active-document">
            <FileText size={19} />
            <div>
              <strong>{uploadResult.filename}</strong>
              <span>Source des questions</span>
            </div>
          </div>

          <div className="quiz-settings">
            <label htmlFor="num-questions">
              Nombre de questions souhaitées
            </label>

            <select
              id="num-questions"
              value={numQuestions}
              onChange={(event) => setNumQuestions(Number(event.target.value))}
            >
              {[3, 5, 10, 15, 20].map((number) => (
                <option key={number} value={number}>
                  {number} questions
                </option>
              ))}
            </select>

            <button
              className="primary-action"
              onClick={handleGenerateQuiz}
              disabled={quizLoading}
            >
              {quizLoading ? (
                <LoaderCircle size={18} className="spin" />
              ) : (
                <ClipboardList size={18} />
              )}

              {quizLoading ? 'Génération en cours...' : 'Générer le QCM'}
            </button>
          </div>

          {quizError && (
            <div className="api-message error-message">
              <AlertCircle size={19} />
              <span>{quizError}</span>
            </div>
          )}

          {quiz.length > 0 && (
            <div className="result-panel">
              <div className="result-heading">
                <CheckCircle2 size={21} />
                <h3>
                  QCM généré : {quiz.length} question(s)
                </h3>
              </div>

              {quiz.map((item, index) => (
                <div className="quiz-question" key={index}>
                  <h4>
                    Question {index + 1} : {item.question}
                  </h4>

                  <div className="quiz-options">
                    {(item.options || []).map((option, optionIndex) => (
                      <label
                        className={`quiz-option ${
                          selectedAnswers[index] === option
                            ? 'selected'
                            : ''
                        }`}
                        key={optionIndex}
                      >
                        <input
                          type="radio"
                          name={`question-${index}`}
                          value={option}
                          checked={selectedAnswers[index] === option}
                          onChange={() =>
                            setSelectedAnswers((previous) => ({
                              ...previous,
                              [index]: option,
                            }))
                          }
                        />

                        <span>{option}</span>
                      </label>
                    ))}
                  </div>

                  {selectedAnswers[index] && (item.correct_answer || item.answer) && (
                    <div className="quiz-correction">
                      {selectedAnswers[index] === (item.correct_answer || item.answer) ? (
                        <span className="correct-answer">
                          <CheckCircle2 size={16} />
                          Bonne réponse !
                        </span>
                      ) : (
                        <span className="wrong-answer">
                          Réponse incorrecte. Bonne réponse : {item.correct_answer || item.answer}
                        </span>
                      )}
                    </div>
                  )}
                </div>
              ))}

              <button
                className="secondary-action"
                onClick={handleGenerateQuiz}
                disabled={quizLoading}
              >
                <RefreshCw size={16} />
                Générer un nouveau QCM
              </button>
            </div>
          )}
        </>
      )}
    </section>
  )

  // --------------------------------------------------
  // PAGE PARAMÈTRES
  // --------------------------------------------------

  const renderSettings = () => (
    <section className="tool-section">
      <div className="section-heading">
        <div>
          <h2>Paramètres</h2>
          <p>Informations sur votre application et votre connexion API.</p>
        </div>
      </div>

      <div className="result-panel">
        <h3>ToroHaySoratra AI</h3>

        <div className="result-information">
          <div>
            <span>Backend</span>
            <strong>FastAPI</strong>
          </div>

          <div>
            <span>Hébergement</span>
            <strong>Altare</strong>
          </div>

          <div>
            <span>État de l'API</span>
            <strong>{apiStatus === 'online' ? 'Connectée' : 'Indisponible'}</strong>
          </div>

          <div>
            <span>Document courant</span>
            <strong>{uploadResult ? uploadResult.filename : 'Aucun'}</strong>
          </div>
        </div>
      </div>
    </section>
  )

  const renderPage = () => {
    switch (activePage) {
      case 'Mes documents':
        return renderDocuments()

      case 'Résumé intelligent':
        return renderSummary()

      case 'Assistant IA':
        return renderAssistant()

      case 'Générateur de QCM':
        return renderQuiz()

      case 'Paramètres':
        return renderSettings()

      default:
        return renderDashboard()
    }
  }

  // --------------------------------------------------
  // INTERFACE PRINCIPALE
  // --------------------------------------------------

  return (
    <div className="app-container">

      {/* SIDEBAR */}
      <aside className={`sidebar ${mobileMenuOpen ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <div className="brand-icon">
            <BookOpen size={25} />
          </div>

          <div className="brand-text">
            <h2>ToroHaySoratra</h2>
            <span>AI ASSISTANT</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMobileMenuOpen(false)}
            aria-label="Fermer le menu"
          >
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-section">
          <span className="sidebar-label">ESPACE DE TRAVAIL</span>

          <nav className="navigation">
            {navigation.map((item) => {
              const Icon = item.icon

              return (
                <button
                  key={item.label}
                  className={`nav-item ${
                    activePage === item.label ? 'active' : ''
                  }`}
                  onClick={() => handleNavigation(item.label)}
                >
                  <Icon size={19} />
                  <span>{item.label}</span>

                  {item.label === 'Mes documents' && (
                    <span className="nav-count">
                      {uploadResult ? 1 : 0}
                    </span>
                  )}
                </button>
              )
            })}
          </nav>
        </div>

        <div className="sidebar-bottom">
          <div className="sidebar-help">
            <div className="help-icon">
              <Sparkles size={19} />
            </div>

            <h4>Votre assistant intelligent</h4>

            <p>
              Comprenez, analysez et exploitez vos documents plus facilement.
            </p>
          </div>

          <button
            className={`nav-item settings-item ${
              activePage === 'Paramètres' ? 'active' : ''
            }`}
            onClick={() => handleNavigation('Paramètres')}
          >
            <Settings size={19} />
            <span>Paramètres</span>
          </button>

          <div className="sidebar-footer">
            <div className="avatar">TH</div>

            <div className="user-info">
              <strong>Utilisateur</strong>
              <span>Espace personnel</span>
            </div>

            <ChevronDown size={17} className="footer-chevron" />
          </div>
        </div>
      </aside>

      {mobileMenuOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* CONTENU PRINCIPAL */}
      <main className="main-content">

        {/* HEADER */}
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu"
              onClick={() => setMobileMenuOpen(true)}
              aria-label="Ouvrir le menu"
            >
              <Menu size={22} />
            </button>

            <div className="breadcrumb">
              <span>Espace de travail</span>
              <span className="breadcrumb-separator">/</span>
              <strong>{activePage}</strong>
            </div>
          </div>

          <div className="topbar-right">
            <div className="api-status">
              <span
                className="status-dot"
                style={{
                  background:
                    apiStatus === 'online'
                      ? '#39b980'
                      : apiStatus === 'offline'
                        ? '#ef6b6b'
                        : '#e6a23c',
                }}
              />

              <span>
                {apiStatus === 'online'
                  ? 'API connectée'
                  : apiStatus === 'offline'
                    ? 'API indisponible'
                    : 'Connexion...'}
              </span>
            </div>

            <button className="icon-button" aria-label="Notifications">
              <Bell size={19} />
            </button>

            <div className="topbar-avatar">TH</div>
          </div>
        </header>

        {/* PAGE ACTIVE */}
        <div className="dashboard-content">
          {renderPage()}

          <footer className="dashboard-footer">
            <div>
              <BookOpen size={17} />
              <span>ToroHaySoratra AI</span>
            </div>

            <span>Comprendre. Apprendre. Progresser.</span>
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App