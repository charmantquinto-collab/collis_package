
document.addEventListener('DOMContentLoaded', () => {
    // Éléments du DOM généraux
    const mainNav = document.getElementById('mainNav');
    const btnInscriptionEleve = document.getElementById('btnInscriptionEleve');
    const btnConnexion = document.getElementById('btnConnexion');
    const accueilSection = document.getElementById('accueil');
    const inscriptionEleveFormSection = document.getElementById('inscriptionEleveForm');
    const connexionFormSection = document.getElementById('connexionForm');
    const dashboardEleveSection = document.getElementById('dashboardEleve');
    const schoolAdminDashboard = document.getElementById('schoolAdminDashboard');
    const teacherDashboard = document.getElementById('teacherDashboard');
    const superAdminDashboard = document.getElementById('superAdminDashboard');
    const politiqueConfidentialiteSection = document.getElementById('politiqueConfidentialiteSection');
    const btnAccepterPolitique = document.getElementById('btnAccepterPolitique');
    const btnRefuserPolitique = document.getElementById('btnRefuserPolitique');

    // Éléments du tableau de bord élève
    const dashboardProfilePic = document.getElementById('dashboardProfilePic');
    const dashboardUserName = document.getElementById('dashboardUserName');
    const featureDetail = document.getElementById('featureDetail');
    const dashboardGrid = document.querySelector('#dashboardEleve .dashboard-grid');

    // Éléments du tableau de bord administrateur d'école
    const adminEcoleNameDisplay = document.getElementById('adminEcoleNameDisplay');
    const adminEcoleMatriculeSpan = document.getElementById('adminEcoleMatricule');
    const adminFeatureDetail = document.getElementById('adminFeatureDetail');
    const schoolAdminDashboardGrid = document.querySelector('#schoolAdminDashboard .dashboard-grid');
    const schoolAdminDashboardItems = document.querySelectorAll('#schoolAdminDashboard .dashboard-item');

    // Éléments du tableau de bord enseignant
    const teacherProfilePic = document.getElementById('teacherProfilePic');
    const teacherUserName = document.getElementById('teacherUserName');
    const teacherFeatureDetail = document.getElementById('teacherFeatureDetail');
    const teacherDashboardGrid = document.querySelector('#teacherDashboard .dashboard-grid');
    const dashboardTeacherItems = document.querySelectorAll('#teacherDashboard .dashboard-item');

    // Éléments du tableau de bord Super-Administrateur
    const superAdminDashboardItems = document.querySelectorAll('#superAdminDashboard .dashboard-item');
    const superAdminFeatureDetail = document.getElementById('superAdminFeatureDetail');
    const btnDeconnexionSuperAdmin = document.getElementById('btnDeconnexionSuperAdmin');

    // Formulaires et éléments d'inscription élève
    const formEtape1 = document.getElementById('formEtape1');
    const formEtape2 = document.getElementById('formEtape2');
    const formEtape3 = document.getElementById('formEtape3');
    const formEtape4 = document.getElementById('formEtape4');
    const confirmationPaiementDiv = document.getElementById('confirmationPaiement');
    const btnActiverCompte = document.getElementById('btnActiverCompte');
    const btnConfirmerActivation = document.getElementById('btnConfirmerActivation');
    const prenomConfirmationSpan = document.getElementById('prenomConfirmation');
    const profilePicInput = document.getElementById('profilePicInput');
    const profilePreview = document.getElementById('profilePreview');

    // Formulaires et éléments de connexion / récupération
    const loginForm = document.getElementById('loginForm');
    const identifiantLoginInput = document.getElementById('identifiantLogin');
    const passwordLoginInput = document.getElementById('passwordLogin');
    const forgotPasswordLink = document.getElementById('forgotPasswordLink');
    const resetPasswordForm = document.getElementById('resetPasswordForm');
    const resetIdentifiantInput = document.getElementById('resetIdentifiant');
    const btnSendResetCode = document.getElementById('btnSendResetCode');
    const enterResetCodeDiv = document.getElementById('enterResetCodeDiv');
    const resetCodeInput = document.getElementById('resetCode');
    const newPasswordInput = document.getElementById('newPassword');
    const confirmNewPasswordInput = document.getElementById('confirmNewPassword');
    const btnResetPassword = document.getElementById('btnResetPassword');
    const btnRetourLoginFromReset = document.getElementById('btnRetourLoginFromReset');

    // Déconnexion
    const btnDeconnexionTeacher = document.getElementById('btnDeconnexionTeacher');
    const btnDeconnexionAdmin = document.getElementById('btnDeconnexionAdmin');
    const btnDeconnexionEleve = document.getElementById('btnDeconnexionEleve');
    const dashboardEleveItems = document.querySelectorAll('#dashboardEleve .dashboard-item');

    // Variables globales
    const API_BASE_URL = 'http://localhost:5000/api';
    let currentLoggedInUser = null;
    let matriculeEleveGlobal = '';
    let hasAcceptedPolicy = false;

    // Configuration par défaut
    const defaultProfilePicUrl = 'https://img.icons8.com/color/96/000000/user-male-circle.png';
    const defaultTeacherPicUrl = 'https://img.icons8.com/color/96/000000/teacher.png';
    const defaultSchoolLogoUrl = 'https://img.icons8.com/ios/100/000000/school.png';

    // Données temporaires pour l'inscription
    let eleveInscriptionData = {};

    // --- Fonctions utilitaires API ---
    async function apiCall(endpoint, options = {}) {
        try {
            const response = await fetch(`${API_BASE_URL}${endpoint}`, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || `HTTP error! status: ${response.status}`);
            }
            
            return data;
        } catch (error) {
            console.error('API call failed:', error);
            throw error;
        }
    }

    // --- Fonctions d'affichage des sections ---
    function showSection(sectionToShow) {
        const sections = [accueilSection, inscriptionEleveFormSection, connexionFormSection, dashboardEleveSection, schoolAdminDashboard, teacherDashboard, politiqueConfidentialiteSection, superAdminDashboard];
        sections.forEach(section => {
            section.style.display = 'none';
            section.classList.remove('active');
        });
        sectionToShow.style.display = 'block';
        sectionToShow.classList.add('active');

        if (sectionToShow === dashboardEleveSection || sectionToShow === schoolAdminDashboard || sectionToShow === teacherDashboard || sectionToShow === politiqueConfidentialiteSection || sectionToShow === superAdminDashboard) {
            mainNav.style.display = 'none';
        } else {
            mainNav.style.display = 'flex';
        }
    }

    // --- Gestion des boutons de navigation ---
    btnInscriptionEleve.addEventListener('click', () => {
        showSection(inscriptionEleveFormSection);
        formEtape1.style.display = 'block';
        formEtape2.style.display = 'none';
        formEtape3.style.display = 'none';
        formEtape4.style.display = 'none';
        confirmationPaiementDiv.style.display = 'none';
        formEtape1.reset();
        formEtape2.reset();
        formEtape3.reset();
        formEtape4.reset();
        eleveInscriptionData = {};
        matriculeEleveGlobal = '';
        profilePreview.src = '#';
        profilePreview.style.display = 'none';
        profilePicInput.value = '';
    });

    btnConnexion.addEventListener('click', () => {
        showSection(connexionFormSection);
        loginForm.style.display = 'block';
        resetPasswordForm.style.display = 'none';
        loginForm.reset();
        identifiantLoginInput.value = '';
        passwordLoginInput.value = '';
    });

    // --- Logique d'inscription Élève ---
    formEtape1.addEventListener('submit', (e) => {
        e.preventDefault();
        eleveInscriptionData = {
            nom: document.getElementById('nom').value,
            postnom: document.getElementById('postnom').value,
            prenom: document.getElementById('prenom').value,
            sexe: document.getElementById('sexe').value,
            date_naissance: document.getElementById('dateNaissance').value,
            nom_tuteur: document.getElementById('nomtuteur').value,
            adresse: document.getElementById('adresse').value,
            province_territoire: document.getElementById('provinceTerritoire').value,
            code_regional: document.getElementById('codeRegional').value.toUpperCase(),
            nom_ecole: document.getElementById('nomEcole').value,
            code_local_ecole: document.getElementById('codeLocalEcole').value.toUpperCase(),
            annee_scolaire: document.getElementById('anneeScolaire').value
        };

        prenomConfirmationSpan.textContent = eleveInscriptionData.prenom;
        alert('Informations personnelles enregistrées. Passez à l\'étape suivante.');
        formEtape1.style.display = 'none';
        formEtape2.style.display = 'block';
    });

    formEtape2.addEventListener('submit', (e) => {
        e.preventDefault();
        eleveInscriptionData.code_classe = document.getElementById('codeClasse').value.toUpperCase();
        eleveInscriptionData.annee_scolaire_code = document.getElementById('anneeScolaireCode').value.toUpperCase();
        eleveInscriptionData.type_ecole = document.getElementById('typeEcole').value;

        alert('Informations spécifiques enregistrées. Passez à l\'étape suivante.');
        formEtape2.style.display = 'none';
        formEtape3.style.display = 'block';
    });

    // Prévisualisation de la photo de profil
    profilePicInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function(e) {
                profilePreview.src = e.target.result;
                profilePreview.style.display = 'block';
                eleveInscriptionData.profile_pic = e.target.result;
            };
            reader.readAsDataURL(file);
        } else {
            profilePreview.src = '#';
            profilePreview.style.display = 'none';
            eleveInscriptionData.profile_pic = null;
        }
    });

    formEtape3.addEventListener('submit', (e) => {
        e.preventDefault();
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirmPassword').value;

        if (password.length < 8) {
            alert('Le mot de passe doit contenir au moins 8 caractères.');
            return;
        }
        if (password !== confirmPassword) {
            alert('Les mots de passe ne correspondent pas.');
            return;
        }
        eleveInscriptionData.password = password;

        alert('Mot de passe enregistré. Passez à l\'étape suivante.');
        formEtape3.style.display = 'none';
        formEtape4.style.display = 'block';
    });

    formEtape4.addEventListener('submit', (e) => {
        e.preventDefault();
        eleveInscriptionData.contact_info = document.getElementById('contactInfo').value;
        alert('Informations de contact enregistrées.');
    });

    btnActiverCompte.addEventListener('click', async () => {
        if (!eleveInscriptionData.contact_info || eleveInscriptionData.contact_info.trim() === '') {
            alert('Veuillez d\'abord saisir votre adresse e-mail ou numéro de téléphone.');
            return;
        }

        try {
            // Enregistrement final de l'élève
            const response = await apiCall('/auth/register/student', {
                method: 'POST',
                body: JSON.stringify(eleveInscriptionData)
            });

            if (response.success) {
                matriculeEleveGlobal = response.matricule;
                alert(`Inscription réussie ! Votre matricule est : ${response.matricule}. Procédez au paiement pour activer votre compte.`);
                
                // Simulation de paiement
                const paymentResponse = await apiCall('/payment/simulate', {
                    method: 'POST',
                    body: JSON.stringify({
                        matricule: response.matricule,
                        amount: 1,
                        currency: 'USD'
                    })
                });

                if (paymentResponse.success) {
                    formEtape4.style.display = 'none';
                    confirmationPaiementDiv.style.display = 'block';
                }
            }
        } catch (error) {
            alert('Erreur lors de l\'inscription: ' + error.message);
        }
    });

    btnConfirmerActivation.addEventListener('click', async () => {
        const codeConfirmation = document.getElementById('codeConfirmation').value;
        
        try {
            const response = await apiCall('/confirm-activation', {
                method: 'POST',
                body: JSON.stringify({
                    code: codeConfirmation,
                    matricule: matriculeEleveGlobal
                })
            });

            if (response.success) {
                alert('Compte élève activé avec succès !');
                showSection(connexionFormSection);
                identifiantLoginInput.value = matriculeEleveGlobal;
            } else {
                alert('Code de confirmation incorrect.');
            }
        } catch (error) {
            alert('Erreur lors de l\'activation: ' + error.message);
        }
    });

    // --- Logique de Connexion ---
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const identifiant = identifiantLoginInput.value.toUpperCase();
        const password = passwordLoginInput.value;

        try {
            const response = await apiCall('/auth/login', {
                method: 'POST',
                body: JSON.stringify({
                    identifiant: identifiant,
                    password: password
                })
            });

            if (response.success) {
                currentLoggedInUser = response.user;
                alert('Connexion réussie ! Veuillez accepter la politique de confidentialité.');
                showSection(politiqueConfidentialiteSection);
            } else {
                alert(response.error || 'Identifiant ou mot de passe incorrect');
            }
        } catch (error) {
            alert('Erreur de connexion: ' + error.message);
        }
    });

    // --- Politique de Confidentialité ---
    btnAccepterPolitique.addEventListener('click', async () => {
        try {
            await apiCall('/privacy-policy/accept', {
                method: 'POST',
                body: JSON.stringify({
                    user_id: currentLoggedInUser.id,
                    user_matricule: currentLoggedInUser.matricule
                })
            });

            hasAcceptedPolicy = true;
            alert('Politique de confidentialité acceptée !');

            // Redirection selon le rôle
            if (currentLoggedInUser.role === 'student') {
                await loadStudentDashboard();
            } else if (currentLoggedInUser.role === 'school_admin') {
                await loadSchoolAdminDashboard();
            } else if (currentLoggedInUser.role === 'teacher') {
                await loadTeacherDashboard();
            } else if (currentLoggedInUser.role === 'super_admin') {
                await loadSuperAdminDashboard();
            }
        } catch (error) {
            alert('Erreur lors de l\'acceptation de la politique: ' + error.message);
        }
    });

    btnRefuserPolitique.addEventListener('click', () => {
        alert('Vous devez accepter la politique de confidentialité pour accéder au tableau de bord.');
        currentLoggedInUser = null;
        showSection(connexionFormSection);
    });

    // --- Récupération de Mot de Passe ---
    forgotPasswordLink.addEventListener('click', (e) => {
        e.preventDefault();
        loginForm.style.display = 'none';
        resetPasswordForm.style.display = 'block';
        enterResetCodeDiv.style.display = 'none';
        resetPasswordForm.reset();
    });

    btnSendResetCode.addEventListener('click', async () => {
        const identifiantEntered = resetIdentifiantInput.value.toUpperCase();
        
        try {
            const response = await apiCall('/auth/reset-password', {
                method: 'POST',
                body: JSON.stringify({
                    action: 'send_code',
                    identifiant: identifiantEntered
                })
            });

            if (response.success) {
                alert(`Code envoyé à votre contact: ${response.contact}`);
                enterResetCodeDiv.style.display = 'block';
            }
        } catch (error) {
            alert('Erreur: ' + error.message);
        }
    });

    btnResetPassword.addEventListener('click', async () => {
        const identifiantToReset = resetIdentifiantInput.value.toUpperCase();
        const enteredResetCode = resetCodeInput.value;
        const newPass = newPasswordInput.value;
        const confirmNewPass = confirmNewPasswordInput.value;

        if (newPass.length < 8) {
            alert('Le nouveau mot de passe doit contenir au moins 8 caractères.');
            return;
        }
        if (newPass !== confirmNewPass) {
            alert('Les nouveaux mots de passe ne correspondent pas.');
            return;
        }

        try {
            const response = await apiCall('/auth/reset-password', {
                method: 'POST',
                body: JSON.stringify({
                    action: 'reset',
                    identifiant: identifiantToReset,
                    code: enteredResetCode,
                    new_password: newPass
                })
            });

            if (response.success) {
                alert('Votre mot de passe a été réinitialisé avec succès !');
                loginForm.style.display = 'block';
                resetPasswordForm.style.display = 'none';
                loginForm.reset();
                identifiantLoginInput.value = identifiantToReset;
            }
        } catch (error) {
            alert('Erreur: ' + error.message);
        }
    });

    btnRetourLoginFromReset.addEventListener('click', () => {
        loginForm.style.display = 'block';
        resetPasswordForm.style.display = 'none';
        loginForm.reset();
    });

    // --- Tableau de Bord Élève ---
    dashboardEleveItems.forEach(item => {
        item.addEventListener('click', () => {
            const feature = item.getAttribute('data-feature');
            displayStudentFeatureDetail(feature);
        });
    });

    async function loadStudentDashboard() {
        showSection(dashboardEleveSection);
        dashboardUserName.textContent = `${currentLoggedInUser.nom} ${currentLoggedInUser.prenom}`;
        dashboardUserName.style.display = 'inline-block';
        
        if (currentLoggedInUser.profile_pic) {
            dashboardProfilePic.src = currentLoggedInUser.profile_pic;
            dashboardProfilePic.style.display = 'block';
        } else {
            dashboardProfilePic.src = defaultProfilePicUrl;
            dashboardProfilePic.style.display = 'block';
        }
        
        featureDetail.style.display = 'none';
        featureDetail.classList.remove('active');
        dashboardGrid.style.display = 'grid';
    }

    async function displayStudentFeatureDetail(feature) {
        dashboardGrid.style.display = 'none';
        dashboardProfilePic.style.display = 'none';
        dashboardUserName.style.display = 'none';

        featureDetail.style.display = 'block';
        featureDetail.classList.add('active');

        let detailMessage = '';

        try {
            switch (feature) {
                case 'monProfil':
                    const studentProfile = await apiCall(`/students/${currentLoggedInUser.matricule}/profile`);
                    detailMessage = `
                        <h4>Mon Profil</h4>
                        <div class="profile-info">
                            <div class="profile-info__item">
                                <img src="${studentProfile.profile_pic || defaultProfilePicUrl}" alt="Photo de profil">
                                <p><strong>Nom Complet:</strong> ${studentProfile.nom} ${studentProfile.postnom} ${studentProfile.prenom}</p>
                            </div>
                            <p><strong>Sexe:</strong> ${studentProfile.sexe || 'N/A'}</p>
                            <p><strong>Date de naissance:</strong> ${studentProfile.date_naissance || 'N/A'}</p>
                            <p><strong>Adresse:</strong> ${studentProfile.adresse || 'N/A'}</p>
                            <p><strong>Province/Territoire:</strong> ${studentProfile.province_territoire || 'N/A'}</p>
                            <p><strong>Nom de l'école:</strong> ${studentProfile.nom_ecole || 'N/A'}</p>
                            <p><strong>Contact:</strong> ${studentProfile.contact_info || 'N/A'}</p>
                            <p><strong>Votre matricule:</strong> ${studentProfile.matricule}</p>
                        </div>
                        <div class="profile-upload">
                            <h4>Mettre à jour ma photo de profil</h4>
                            <img id="profilePreviewInDetail" src="${studentProfile.profile_pic || defaultProfilePicUrl}" alt="Aperçu de la photo de profil" style="${studentProfile.profile_pic ? 'display: block;' : 'display: none;'}">
                            <label for="profilePicInputDetail">Sélectionner une nouvelle image:</label>
                            <input type="file" id="profilePicInputDetail" accept="image/jpeg, image/png, image/gif">
                            <button id="saveProfilePicBtn" class="btn primary"> Enregistrer la photo</button>
                        </div>
                    `;
                    
                    setTimeout(() => {
                        const profilePicInputDetail = document.getElementById('profilePicInputDetail');
                        const profilePreviewInDetail = document.getElementById('profilePreviewInDetail');
                        const saveProfilePicBtn = document.getElementById('saveProfilePicBtn');

                        profilePicInputDetail.addEventListener('change', function(e) {
                            const file = e.target.files[0];
                            if (file) {
                                const reader = new FileReader();
                                reader.onload = function(e) {
                                    profilePreviewInDetail.src = e.target.result;
                                    profilePreviewInDetail.style.display = 'block';
                                };
                                reader.readAsDataURL(file);
                            }
                        });

                        saveProfilePicBtn.addEventListener('click', async () => {
                            const file = profilePicInputDetail.files[0];
                            if (file) {
                                const reader = new FileReader();
                                reader.onload = async function(e) {
                                    try {
                                        await apiCall('/upload/profile-picture', {
                                            method: 'POST',
                                            body: JSON.stringify({
                                                user_matricule: currentLoggedInUser.matricule,
                                                image_data: e.target.result
                                            })
                                        });
                                        alert('Photo de profil mise à jour avec succès !');
                                        dashboardProfilePic.src = e.target.result;
                                    } catch (error) {
                                        alert('Erreur: ' + error.message);
                                    }
                                };
                                reader.readAsDataURL(file);
                            } else {
                                alert('Veuillez sélectionner une image à télécharger.');
                            }
                        });
                    }, 0);
                    break;

                case 'mesResultats':
                    const results = await apiCall(`/students/${currentLoggedInUser.matricule}/results`);
                    detailMessage = `
                        <h4>Mes Résultats Scolaires</h4>
                        <div id="studentResultsDisplay"></div>
                    `;
                    
                    setTimeout(() => {
                        displayStudentResults(results);
                    }, 0);
                    break;

                case 'monEcole':
                    const schoolInfo = await apiCall(`/students/${currentLoggedInUser.matricule}/school-info`);
                    detailMessage = `
                        <h4>Informations de votre École</h4>
                        <div class="school-info-display">
                            ${schoolInfo.logo ? `<img src="${schoolInfo.logo}" alt="Logo de l'école">` : ''}
                            <p><strong>Nom:</strong> ${schoolInfo.nom}</p>
                            <p><strong>Matricule:</strong> ${schoolInfo.matricule}</p>
                            <p><strong>Adresse:</strong> ${schoolInfo.adresse || 'N/A'}</p>
                            <p><strong>Contact:</strong> ${schoolInfo.contact || 'N/A'}</p>
                        </div>
                    `;
                    break;

                case 'contenusEducatifs':
                    detailMessage = `
                        <h3>Contenus Éducatifs</h3>
                        <p>Explorez des cours, des vidéos, des documents et des quiz pour approfondir vos connaissances.</p>
                        <button class='btn primary'>Accéder aux contenus</button>
                    `;
                    break;

                case 'orientationScolaire':
                    detailMessage = `
                        <h3>Orientation Scolaire</h3>
                        <p>Découvrez des suggestions de filières d'études basées sur vos résultats et vos intérêts.</p>
                        <button class='btn primary'>Lancer l'évaluation</button>
                    `;
                    break;

                case 'calendrier':
                    const calendarEvents = await apiCall(`/students/${currentLoggedInUser.matricule}/calendar`);
                    detailMessage = `
                        <h4>Mon Calendrier Scolaire</h4>
                        <div id="studentCalendarDisplay"></div>
                    `;
                    
                    setTimeout(() => {
                        displayStudentCalendar(calendarEvents);
                    }, 0);
                    break;

                case 'paiements':
                    detailMessage = `
                        <h3>Paiements</h3>
                        <p>Retrouvez l'historique de vos paiements, téléchargez vos reçus PDF.</p>
                        <button class='btn primary'>Voir l'historique des paiements</button>
                    `;
                    break;

                case 'identifiantMatricule':
                    detailMessage = `
                        <h3>Identifiant/Matricule</h3>
                        <p>Votre numéro matricule unique pour EduCongo est : <strong>${currentLoggedInUser.matricule}</strong>.</p>
                    `;
                    break;

                case 'messagesAnnonces':
                    const announcements = await apiCall(`/students/${currentLoggedInUser.matricule}/announcements`);
                    detailMessage = `
                        <h4>Messages / Annonces</h4>
                        <div id="studentAnnouncementsDisplay"></div>
                    `;
                    
                    setTimeout(() => {
                        displayStudentAnnouncements(announcements);
                    }, 0);
                    break;

                case 'simulationsExamen':
                    detailMessage = `
                        <h3>Simulations d'examen</h3>
                        <p>Préparez-vous aux examens nationaux (ENAFEP, TENAFEP, EXETAT) avec des exercices chronométrés et des corrections détaillées.</p>
                        <button class='btn primary'>Commencer une simulation</button>
                    `;
                    break;

                case 'demandesTransfert':
                    detailMessage = `
                        <h3>Demandes / Transfert</h3>
                        <p>Effectuez des demandes de changement d'école ou signalez un transfert d'établissement.</p>
                        <button class='btn primary'>Faire une demande</button>
                    `;
                    break;

                case 'statistiquesPersonnelles':
                    detailMessage = `
                        <h3>Statistiques personnelles</h3>
                        <p>Suivez vos performances académiques à l'aide de graphiques et de statistiques personnalisées.</p>
                        <button class='btn primary'>Voir mes statistiques</button>
                    `;
                    break;

                case 'notifications':
                    detailMessage = `
                        <h3>Notifications</h3>
                        <p>Recevez des alertes par SMS/email pour les codes de confirmation, les paiements validés, les nouveaux résultats et les messages de l'école.</p>
                        <button class='btn primary'>Gérer mes notifications</button>
                    `;
                    break;

                case 'documentsOfficiels':
                    detailMessage = `
                        <h3>Documents Officiels</h3>
                        <p>Téléchargez vos documents officiels : attestations, carte élève, fiche d'inscription.</p>
                        <button class='btn primary'>Télécharger un document</button>
                    `;
                    break;

                case 'supportAide':
                    detailMessage = `
                        <h3>Support / Aide</h3>
                        <p>Contactez l'équipe EduCongo pour toute assistance ou question.</p>
                        <p><strong>Email:</strong> support@educongo.com</p>
                        <p><strong>Téléphone:</strong> +243 899 000 123</p>
                        <button class='btn primary'>Envoyer un message au support</button>
                    `;
                    break;

                default:
                    detailMessage = `<h3>Fonctionnalité en cours de développement</h3><p>Les informations pour cette section ne sont pas encore disponibles. Merci de votre patience !</p>`;
            }
        } catch (error) {
            detailMessage = `<p>Erreur lors du chargement: ${error.message}</p>`;
        }

        featureDetail.innerHTML = `${detailMessage}
                                   <button id="btnRetourDashboardEleve" class="btn secondary" style="margin-top: 20px;">Retour au Tableau de bord</button>`;

        document.getElementById('btnRetourDashboardEleve').addEventListener('click', () => {
            featureDetail.classList.remove('active');
            setTimeout(() => {
                featureDetail.style.display = 'none';
                dashboardGrid.style.display = 'grid';
                dashboardProfilePic.style.display = 'block';
                dashboardUserName.style.display = 'inline-block';
            }, 500);
        });
    }

    function displayStudentResults(results) {
        const studentResultsDisplayDiv = document.getElementById('studentResultsDisplay');
        studentResultsDisplayDiv.innerHTML = '';

        if (results.length === 0) {
            studentResultsDisplayDiv.innerHTML = '<p>Aucun résultat publié pour le moment.</p>';
            return;
        }

        results.forEach((result) => {
            const resultBlock = document.createElement('div');
            resultBlock.className = 'results-list';

            let totalScore = 0;
            let numberOfSubjects = 0;
            let subjectsHtml = '';

            for (const subject in result.notes) {
                const score = result.notes[subject];
                totalScore += score;
                numberOfSubjects++;
                const isFailed = score < 50;

                subjectsHtml += `
                    <div class="result-item ${isFailed ? 'failed' : ''}">
                        <span class="subject">${subject}:</span>
                        <span class="score">${score}/100</span>
                    </div>
                `;
            }

            const overallAverage = numberOfSubjects > 0 ? (totalScore / numberOfSubjects).toFixed(2) : 0;
            const overallPassed = overallAverage >= 50;

            resultBlock.innerHTML = `
                <h4>${result.periode} - Année Scolaire: ${result.annee_scolaire}</h4>
                ${subjectsHtml}
                <p><strong>Moyenne générale:</strong> ${overallAverage}%</p>
                <div class="results-summary ${overallPassed ? 'passed' : 'failed'}">
                    Statut: ${overallPassed ? 'Réussi' : 'Échec'}
                </div>
                <p><em>Publié le: ${result.date_publication}</em></p>
                <button class="btn secondary" style="margin-top: 10px;">Télécharger le bulletin</button>
            `;
            studentResultsDisplayDiv.appendChild(resultBlock);
        });
    }

    function displayStudentCalendar(events) {
        const studentCalendarDisplayDiv = document.getElementById('studentCalendarDisplay');
        studentCalendarDisplayDiv.innerHTML = '';

        if (events.length === 0) {
            studentCalendarDisplayDiv.innerHTML = '<p>Aucun événement au calendrier pour le moment.</p>';
            return;
        }

        events.forEach(event => {
            const eventBlock = document.createElement('div');
            eventBlock.className = 'calendar-event';
            eventBlock.innerHTML = `
                <p><strong>Date:</strong> ${event.date} - <strong>${event.title}</strong></p>
                ${event.description ? `<p>${event.description}</p>` : ''}
            `;
            studentCalendarDisplayDiv.appendChild(eventBlock);
        });
    }

    function displayStudentAnnouncements(announcements) {
        const studentAnnouncementsDisplayDiv = document.getElementById('studentAnnouncementsDisplay');
        studentAnnouncementsDisplayDiv.innerHTML = '';

        if (announcements.length === 0) {
            studentAnnouncementsDisplayDiv.innerHTML = '<p>Aucune annonce pour le moment.</p>';
            return;
        }

        announcements.forEach(ann => {
            const p = document.createElement('p');
            p.innerHTML = `<strong>${ann.title}</strong> (${ann.date})<br/>${ann.content}`;
            studentAnnouncementsDisplayDiv.appendChild(p);
        });
    }

    // Déconnexion Élève
    btnDeconnexionEleve.addEventListener('click', () => {
        currentLoggedInUser = null;
        hasAcceptedPolicy = false;
        showSection(accueilSection);
    });

    // --- Tableau de Bord Administrateur d'École ---
    async function loadSchoolAdminDashboard() {
        showSection(schoolAdminDashboard);
        
        try {
            const schoolInfo = await apiCall(`/schools/${currentLoggedInUser.school_matricule}`);
            adminEcoleNameDisplay.textContent = schoolInfo.nom;
            adminEcoleMatriculeSpan.textContent = schoolInfo.matricule;
        } catch (error) {
            adminEcoleNameDisplay.textContent = currentLoggedInUser.nom_ecole;
            adminEcoleMatriculeSpan.textContent = currentLoggedInUser.school_matricule;
        }
        
        adminFeatureDetail.style.display = 'none';
        adminFeatureDetail.classList.remove('active');
        schoolAdminDashboardGrid.style.display = 'grid';
    }

    schoolAdminDashboardItems.forEach(item => {
        item.addEventListener('click', () => {
            const feature = item.getAttribute('data-feature');
            displayAdminFeatureDetail(feature);
        });
    });

    async function displayAdminFeatureDetail(feature) {
        schoolAdminDashboardGrid.style.display = 'none';
        adminEcoleNameDisplay.style.display = 'none';
        adminEcoleMatriculeSpan.style.display = 'none';

        adminFeatureDetail.style.display = 'block';
        adminFeatureDetail.classList.add('active');

        let detailHtml = '';

        try {
            switch (feature) {
                case 'manageSchoolLogo':
                    const schoolInfo = await apiCall(`/schools/${currentLoggedInUser.school_matricule}`);
                    detailHtml = `
                        <h3>🖼️ Gérer le Logo de l'École</h3>
                        <form id="formUploadSchoolLogo">
                            <img id="schoolLogoPreview" src="${schoolInfo.logo || defaultSchoolLogoUrl}" alt="Logo de l'école" style="${schoolInfo.logo ? 'display: block;' : 'display: none;'}">
                            <label for="schoolLogoInput">Télécharger un logo:</label>
                            <input type="file" id="schoolLogoInput" accept="image/jpeg, image/png, image/gif">
                            <button type="submit" class="btn primary">Enregistrer le logo</button>
                        </form>
                    `;
                    
                    setTimeout(() => {
                        const formUploadSchoolLogo = document.getElementById('formUploadSchoolLogo');
                        const schoolLogoInput = document.getElementById('schoolLogoInput');
                        const schoolLogoPreview = document.getElementById('schoolLogoPreview');

                        schoolLogoInput.addEventListener('change', function(e) {
                            const file = e.target.files[0];
                            if (file) {
                                const reader = new FileReader();
                                reader.onload = function(e) {
                                    schoolLogoPreview.src = e.target.result;
                                    schoolLogoPreview.style.display = 'block';
                                };
                                reader.readAsDataURL(file);
                            }
                        });

                        formUploadSchoolLogo.addEventListener('submit', async (e) => {
                            e.preventDefault();
                            const file = schoolLogoInput.files[0];
                            if (file) {
                                const reader = new FileReader();
                                reader.onload = async function(e) {
                                    try {
                                        await apiCall('/upload/school-logo', {
                                            method: 'POST',
                                            body: JSON.stringify({
                                                school_matricule: currentLoggedInUser.school_matricule,
                                                logo_data: e.target.result
                                            })
                                        });
                                        alert('Logo de l\'école enregistré avec succès !');
                                    } catch (error) {
                                        alert('Erreur: ' + error.message);
                                    }
                                };
                                reader.readAsDataURL(file);
                            } else {
                                alert('Veuillez sélectionner un fichier image.');
                            }
                        });
                    }, 0);
                    break;

                case 'publishAnnouncement':
                    detailHtml = `
                        <h3>📢 Publier une Annonce</h3>
                        <form id="formPublishAnnouncement">
                            <label for="announcementTitle">Titre:</label>
                            <input type="text" id="announcementTitle" required>
                            <label for="announcementContent">Contenu:</label>
                            <textarea id="announcementContent" rows="4" required></textarea>
                            <button type="submit" class="btn primary">Publier l'annonce</button>
                        </form>
                        <div class="announcement-list">
                            <h4>Annonces Publiées:</h4>
                            <div id="publishedAnnouncements"></div>
                        </div>
                    `;
                    
                    setTimeout(async () => {
                        const formPublishAnnouncement = document.getElementById('formPublishAnnouncement');
                        const publishedAnnouncementsDiv = document.getElementById('publishedAnnouncements');

                        formPublishAnnouncement.addEventListener('submit', async (e) => {
                            e.preventDefault();
                            const title = document.getElementById('announcementTitle').value;
                            const content = document.getElementById('announcementContent').value;

                            try {
                                await apiCall(`/schools/${currentLoggedInUser.school_matricule}/announcements`, {
                                    method: 'POST',
                                    body: JSON.stringify({
                                        title: title,
                                        content: content
                                    })
                                });
                                alert('Annonce publiée avec succès !');
                                formPublishAnnouncement.reset();
                                displayAdminAnnouncements();
                            } catch (error) {
                                alert('Erreur: ' + error.message);
                            }
                        });

                        async function displayAdminAnnouncements() {
                            try {
                                const announcements = await apiCall(`/schools/${currentLoggedInUser.school_matricule}/announcements`);
                                publishedAnnouncementsDiv.innerHTML = '';
                                
                                if (announcements.length === 0) {
                                    publishedAnnouncementsDiv.innerHTML = '<p>Aucune annonce publiée.</p>';
                                    return;
                                }

                                announcements.forEach(ann => {
                                    const p = document.createElement('p');
                                    p.innerHTML = `<strong>${ann.title}</strong> (${ann.date})<br/>${ann.content}`;
                                    publishedAnnouncementsDiv.appendChild(p);
                                });
                            } catch (error) {
                                publishedAnnouncementsDiv.innerHTML = '<p>Erreur lors du chargement des annonces.</p>';
                            }
                        }

                        displayAdminAnnouncements();
                    }, 0);
                    break;

                case 'publishResults':
                    detailHtml = `
                        <h3>📊 Publier les Résultats</h3>
                        <p>Dans une version complète d'EduCongo, vous pourrez <strong>importer les résultats en masse via un fichier Excel</strong> pour plus d'efficacité. Pour cette simulation, veuillez saisir les notes manuellement.</p>
                        <form id="formPublishResults">
                            <label for="resultMatricule">Matricule de l'élève (Ex: SK01-E0001-C01-EDU0001-A25-1):</label>
                            <input type="text" id="resultMatricule" placeholder="Ex: SK01-E0001-C01-EDU0001-A25-1" required>

                            <label for="resultAnneeScolaire">Année Scolaire (Ex: 2024-2025):</label>
                            <input type="text" id="resultAnneeScolaire" placeholder="Ex: 2024-2025" required>

                            <label for="resultPeriode">Période (Ex: Premier Trimestre, EXETAT):</label>
                            <input type="text" id="resultPeriode" placeholder="Ex: Premier Trimestre" required>

                            <h4>Notes par Matière (Max 100):</h4>
                            <label for="noteMath">Mathématiques:</label>
                            <input type="number" id="noteMath" min="0" max="100" required>

                            <label for="noteFrancais">Français:</label>
                            <input type="number" id="noteFrancais" min="0" max="100" required>

                            <label for="noteAnglais">Anglais:</label>
                            <input type="number" id="noteAnglais" min="0" max="100" required>

                            <label for="noteHistoire">Histoire:</label>
                            <input type="number" id="noteHistoire" min="0" max="100" required>

                            <label for="noteGeographie">Géographie:</label>
                            <input type="number" id="noteGeographie" min="0" max="100" required>

                            <label for="noteSciences">Sciences (Physique, Chimie, Bio):</label>
                            <input type="number" id="noteSciences" min="0" max="100" required>

                            <button type="submit" class="btn primary">Publier les résultats</button>
                        </form>
                        <div class="results-list">
                            <h4>Résultats Récemment Publiés:</h4>
                            <div id="publishedResultsList"></div>
                        </div>
                    `;
                    
                    setTimeout(async () => {
                        const formPublishResults = document.getElementById('formPublishResults');
                        const publishedResultsListDiv = document.getElementById('publishedResultsList');

                        formPublishResults.addEventListener('submit', async (e) => {
                            e.preventDefault();
                            const matricule = document.getElementById('resultMatricule').value;
                            const anneeScolaire = document.getElementById('resultAnneeScolaire').value;
                            const periode = document.getElementById('resultPeriode').value;
                            const notes = {
                                Mathématiques: document.getElementById('noteMath').value,
                                Français: document.getElementById('noteFrancais').value,
                                Anglais: document.getElementById('noteAnglais').value,
                                Histoire: document.getElementById('noteHistoire').value,
                                Géographie: document.getElementById('noteGeographie').value,
                                Sciences: document.getElementById('noteSciences').value
                            };

                            try {
                                await apiCall(`/schools/${currentLoggedInUser.school_matricule}/results`, {
                                    method: 'POST',
                                    body: JSON.stringify({
                                        matricule_eleve: matricule,
                                        annee_scolaire: anneeScolaire,
                                        periode: periode,
                                        notes: notes
                                    })
                                });
                                alert('Résultats publiés avec succès !');
                                formPublishResults.reset();
                                displayAdminResults();
                            } catch (error) {
                                alert('Erreur: ' + error.message);
                            }
                        });

                        async function displayAdminResults() {
                            try {
                                // Pour l'instant, on affiche un message car l'endpoint pour récupérer tous les résultats n'existe pas
                                publishedResultsListDiv.innerHTML = '<p>Les résultats ont été publiés avec succès. Les élèves peuvent maintenant les consulter.</p>';
                            } catch (error) {
                                publishedResultsListDiv.innerHTML = '<p>Erreur lors du chargement des résultats.</p>';
                            }
                        }

                        displayAdminResults();
                    }, 0);
                    break;

                case 'manageCalendar':
                    detailHtml = `
                        <h3>📅 Gérer le Calendrier Scolaire</h3>
                        <form id="formPublishCalendarEvent">
                            <label for="eventDate">Date de l'événement:</label>
                            <input type="date" id="eventDate" required>
                            <label for="eventTitle">Titre de l'événement:</label>
                            <input type="text" id="eventTitle" required>
                            <label for="eventDescription">Description:</label>
                            <textarea id="eventDescription" rows="3"></textarea>
                            <button type="submit" class="btn primary">Ajouter à l'agenda</button>
                        </form>
                        <div class="calendar-list">
                            <h4>Événements du Calendrier:</h4>
                            <div id="publishedCalendarEvents"></div>
                        </div>
                    `;
                    
                    setTimeout(async () => {
                        const formPublishCalendarEvent = document.getElementById('formPublishCalendarEvent');
                        const publishedCalendarEventsDiv = document.getElementById('publishedCalendarEvents');

                        formPublishCalendarEvent.addEventListener('submit', async (e) => {
                            e.preventDefault();
                            const date = document.getElementById('eventDate').value;
                            const title = document.getElementById('eventTitle').value;
                            const description = document.getElementById('eventDescription').value;

                            try {
                                await apiCall(`/schools/${currentLoggedInUser.school_matricule}/calendar`, {
                                    method: 'POST',
                                    body: JSON.stringify({
                                        date: date,
                                        title: title,
                                        description: description
                                    })
                                });
                                alert('Événement ajouté avec succès !');
                                formPublishCalendarEvent.reset();
                                displayAdminCalendarEvents();
                            } catch (error) {
                                alert('Erreur: ' + error.message);
                            }
                        });

                        async function displayAdminCalendarEvents() {
                            try {
                                const events = await apiCall(`/schools/${currentLoggedInUser.school_matricule}/calendar`);
                                publishedCalendarEventsDiv.innerHTML = '';
                                
                                if (events.length === 0) {
                                    publishedCalendarEventsDiv.innerHTML = '<p>Aucun événement.</p>';
                                    return;
                                }

                                events.forEach(event => {
                                    const div = document.createElement('div');
                                    div.className = 'calendar-event';
                                    div.innerHTML = `
                                        <strong>${event.date}</strong>: ${event.title}<br/>
                                        ${event.description ? `<small>${event.description}</small>` : ''}
                                    `;
                                    publishedCalendarEventsDiv.appendChild(div);
                                });
                            } catch (error) {
                                publishedCalendarEventsDiv.innerHTML = '<p>Erreur lors du chargement des événements.</p>';
                            }
                        }

                        displayAdminCalendarEvents();
                    }, 0);
                    break;

                case 'manageSchoolInfo':
                    const schoolInfo = await apiCall(`/schools/${currentLoggedInUser.school_matricule}`);
                    detailHtml = `
                        <h3>⚙️ Gérer les infos de l'école</h3>
                        <p>Mettez à jour les informations générales de votre établissement.</p>
                        <form id="formManageSchoolInfo">
                            <label for="editNomEcoleAdmin">Nom de l'école:</label>
                            <input type="text" id="editNomEcoleAdmin" value="${schoolInfo.nom}" required>

                            <label for="editAdresseEcoleAdmin">Adresse de l'école:</label>
                            <input type="text" id="editAdresseEcoleAdmin" value="${schoolInfo.adresse || ''}">

                            <label for="editContactEcoleAdmin">Contact de l'école:</label>
                            <input type="text" id="editContactEcoleAdmin" value="${schoolInfo.contact || ''}">

                            <button type="submit" class="btn primary">Mettre à jour les informations</button>
                        </form>
                    `;
                    
                    setTimeout(() => {
                        const formManageSchoolInfo = document.getElementById('formManageSchoolInfo');
                        
                        formManageSchoolInfo.addEventListener('submit', async (e) => {
                            e.preventDefault();
                            const nom = document.getElementById('editNomEcoleAdmin').value;
                            const adresse = document.getElementById('editAdresseEcoleAdmin').value;
                            const contact = document.getElementById('editContactEcoleAdmin').value;

                            try {
                                await apiCall(`/schools/${currentLoggedInUser.school_matricule}`, {
                                    method: 'PUT',
                                    body: JSON.stringify({
                                        nom: nom,
                                        adresse: adresse,
                                        contact: contact
                                    })
                                });
                                alert('Informations mises à jour avec succès !');
                                adminEcoleNameDisplay.textContent = nom;
                            } catch (error) {
                                alert('Erreur: ' + error.message);
                            }
                        });
                    }, 0);
                    break;

                case 'manageStudents':
                    const students = await apiCall(`/schools/${currentLoggedInUser.school_matricule}/students`);
                    let studentsHtml = '<h4>Élèves de l\'école:</h4>';
                    
                    if (students.length === 0) {
                        studentsHtml += '<p>Aucun élève inscrit.</p>';
                    } else {
                        students.forEach(student => {
                            studentsHtml += `
                                <p><strong>${student.nom} ${student.prenom}</strong> (Matricule: ${student.matricule}) - Classe: ${student.code_classe || 'N/A'}</p>
                            `;
                        });
                    }
                    
                    detailHtml = `
                        <h3>🧑‍🎓 Gérer les élèves</h3>
                        <p>Ceci est l'interface pour voir la liste de vos élèves et gérer leurs informations.</p>
                        ${studentsHtml}
                        <button class="btn secondary" style="margin-top: 15px;">Voir la liste complète des élèves</button>
                    `;
                    break;

                default:
                    detailHtml = "<h3>Fonctionnalité en cours de développement</h3><p>Les informations pour cette section ne sont pas encore disponibles. Merci de votre patience !</p>";
            }
        } catch (error) {
            detailHtml = `<p>Erreur lors du chargement: ${error.message}</p>`;
        }

        adminFeatureDetail.innerHTML = `
            <h3>${schoolAdminDashboardItems.find(item => item.getAttribute('data-feature') === feature).querySelector('h3').textContent}</h3>
            ${detailHtml}
            <button id="btnRetourAdminDashboard" class="btn secondary" style="margin-top: 20px;">Retour au Tableau de bord</button>
        `;

        document.getElementById('btnRetourAdminDashboard').addEventListener('click', () => {
            adminFeatureDetail.classList.remove('active');
            setTimeout(() => {
                adminFeatureDetail.style.display = 'none';
                schoolAdminDashboardGrid.style.display = 'grid';
                adminEcoleNameDisplay.style.display = 'inline-block';
                adminEcoleMatriculeSpan.style.display = 'inline-block';
            }, 500);
        });
    }

    // Déconnexion Admin
    btnDeconnexionAdmin.addEventListener('click', () => {
        currentLoggedInUser = null;
        hasAcceptedPolicy = false;
        showSection(accueilSection);
    });

    // --- Tableau de Bord Enseignant ---
    async function loadTeacherDashboard() {
        showSection(teacherDashboard);
        teacherUserName.textContent = `${currentLoggedInUser.nom} ${currentLoggedInUser.prenom}`;
        teacherUserName.style.display = 'inline-block';
        
        if (currentLoggedInUser.profile_pic) {
            teacherProfilePic.src = currentLoggedInUser.profile_pic;
            teacherProfilePic.style.display = 'block';
        } else {
            teacherProfilePic.src = defaultTeacherPicUrl;
            teacherProfilePic.style.display = 'block';
        }
        
        teacherFeatureDetail.style.display = 'none';
        teacherFeatureDetail.classList.remove('active');
        teacherDashboardGrid.style.display = 'grid';
    }

    dashboardTeacherItems.forEach(item => {
        item.addEventListener('click', () => {
            const feature = item.getAttribute('data-feature');
            displayTeacherFeatureDetail(feature);
        });
    });

    async function displayTeacherFeatureDetail(feature) {
        teacherDashboardGrid.style.display = 'none';
        teacherProfilePic.style.display = 'none';
        teacherUserName.style.display = 'none';

        teacherFeatureDetail.style.display = 'block';
        teacherFeatureDetail.classList.add('active');

        let detailHtml = '';

        try {
            switch (feature) {
                case 'monProfilEnseignant':
                    detailHtml = `
                        <h4>Mon Profil</h4>
                        <div class="profile-info">
                            <div class="profile-info__item">
                                <img id="teacherProfilePreviewInDetail" src="${currentLoggedInUser.profile_pic || defaultTeacherPicUrl}" alt="Photo de profil enseignant">
                                <p><strong>Nom Complet:</strong> ${currentLoggedInUser.nom} ${currentLoggedInUser.postnom} ${currentLoggedInUser.prenom}</p>
                            </div>
                            <p><strong>Matricule Enseignant:</strong> ${currentLoggedInUser.matricule}</p>
                            <p><strong>École:</strong> ${currentLoggedInUser.nom_ecole}</p>
                            <p><strong>Contact:</strong> ${currentLoggedInUser.contact_info || 'N/A'}</p>
                            <p>Gérez votre mot de passe et vos informations de contact.</p>
                        </div>
                        <div class="profile-upload">
                            <h4>Mettre à jour ma photo de profil</h4>
                            <label for="teacherProfilePicInputDetail">Sélectionner une nouvelle image (JPG, PNG, GIF):</label>
                            <input type="file" id="teacherProfilePicInputDetail" accept="image/jpeg, image/png, image/gif">
                            <button id="saveTeacherProfilePicBtn" class="btn primary">Enregistrer la photo</button>
                        </div>
                    `;
                    
                    setTimeout(() => {
                        const teacherProfilePicInputDetail = document.getElementById('teacherProfilePicInputDetail');
                        const teacherProfilePreviewInDetail = document.getElementById('teacherProfilePreviewInDetail');
                        const saveTeacherProfilePicBtn = document.getElementById('saveTeacherProfilePicBtn');

                        teacherProfilePreviewInDetail.src = currentLoggedInUser.profile_pic || defaultTeacherPicUrl;
                        teacherProfilePreviewInDetail.style.display = 'block';

                        teacherProfilePicInputDetail.addEventListener('change', function(e) {
                            const file = e.target.files[0];
                            if (file) {
                                const reader = new FileReader();
                                reader.onload = function(e) {
                                    teacherProfilePreviewInDetail.src = e.target.result;
                                    teacherProfilePreviewInDetail.style.display = 'block';
                                };
                                reader.readAsDataURL(file);
                            }
                        });

                        saveTeacherProfilePicBtn.addEventListener('click', async () => {
                            const file = teacherProfilePicInputDetail.files[0];
                            if (file) {
                                const reader = new FileReader();
                                reader.onload = async function(e) {
                                    try {
                                        await apiCall('/upload/profile-picture', {
                                            method: 'POST',
                                            body: JSON.stringify({
                                                user_matricule: currentLoggedInUser.matricule,
                                                image_data: e.target.result
                                            })
                                        });
                                        alert('Photo de profil enseignant mise à jour avec succès !');
                                        teacherProfilePic.src = e.target.result;
                                    } catch (error) {
                                        alert('Erreur: ' + error.message);
                                    }
                                };
                                reader.readAsDataURL(file);
                            } else {
                                alert('Veuillez sélectionner une image à télécharger.');
                            }
                        });
                    }, 0);
                    break;

                case 'mesClassesEleves':
                    // Pour l'instant, affichage basique car l'endpoint spécifique n'existe pas
                    detailHtml = `
                        <h4>Mes Classes & Élèves</h4>
                        <p>Accédez à vos listes de classe, consultez les profils de vos élèves et leur historique.</p>
                        <p><strong>Fonctionnalité en cours de développement</strong></p>
                        <p>Cette section permettra de:</p>
                        <ul>
                            <li>Voir la liste de vos classes attribuées</li>
                            <li>Consulter les profils détaillés de vos élèves</li>
                            <li>Accéder à l'historique académique de chaque élève</li>
                            <li>Gérer les listes de présence par classe</li>
                        </ul>
                        <button class="btn primary">Gérer les élèves de mes classes</button>
                    `;
                    break;

                case 'saisieNotes':
                    detailHtml = `
                        <h4>Saisie et Publication des Notes</h4>
                        <p>Cette section vous permet de saisir et de publier les notes de vos élèves. Dans une version complète, vous pourrez importer des fichiers Excel pour une saisie en masse.</p>
                        <form id="teacherEnterScoresForm">
                            <label for="teacherStudentMatricule">Matricule de l'élève:</label>
                            <input type="text" id="teacherStudentMatricule" placeholder="Entrez le matricule de l'élève" required>
                            <label for="teacherAnneeScolaire">Année Scolaire (Ex: 2024-2025):</label>
                            <input type="text" id="teacherAnneeScolaire" placeholder="Ex: 2024-2025" required>
                            <label for="teacherPeriode">Période (Ex: Premier Trimestre, EXETAT):</label>
                            <input type="text" id="teacherPeriode" placeholder="Ex: Premier Trimestre" required>
                            <label for="teacherSubject">Matière:</label>
                            <input type="text" id="teacherSubject" placeholder="Ex: Mathématiques" required>
                            <label for="teacherScore">Note (sur 100):</label>
                            <input type="number" id="teacherScore" min="0" max="100" required>
                            <button type="submit" class="btn primary">Enregistrer la note</button>
                        </form>
                        <p style="margin-top: 15px;"><strong>Note:</strong> La publication des résultats finaux (bulletins) est généralement gérée par l'administrateur de l'école après consolidation des notes de toutes les matières.</p>
                    `;
                    
                    setTimeout(() => {
                        const teacherEnterScoresForm = document.getElementById('teacherEnterScoresForm');
                        if (teacherEnterScoresForm) {
                            teacherEnterScoresForm.addEventListener('submit', async (e) => {
                                e.preventDefault();
                                const matricule = document.getElementById('teacherStudentMatricule').value;
                                const anneeScolaire = document.getElementById('teacherAnneeScolaire').value;
                                const periode = document.getElementById('teacherPeriode').value;
                                const subject = document.getElementById('teacherSubject').value;
                                const score = document.getElementById('teacherScore').value;

                                try {
                                    // Utiliser l'endpoint de publication des résultats de l'école
                                    await apiCall(`/schools/${currentLoggedInUser.school_matricule}/results`, {
                                        method: 'POST',
                                        body: JSON.stringify({
                                            matricule_eleve: matricule,
                                            annee_scolaire: anneeScolaire,
                                            periode: periode,
                                            notes: { [subject]: parseInt(score) }
                                        })
                                    });
                                    alert(`Note de ${score}/100 pour ${subject} de l'élève ${matricule} enregistrée !`);
                                    teacherEnterScoresForm.reset();
                                } catch (error) {
                                    alert('Erreur: ' + error.message);
                                }
                            });
                        }
                    }, 0);
                    break;

                case 'suiviPresences':
                    detailHtml = `
                        <h4>Suivi des Présences</h4>
                        <p>Enregistrez et consultez les présences et absences de vos élèves par classe et par jour.</p>
                        <form>
                            <label for="presenceClass">Classe:</label>
                            <select id="presenceClass">
                                <option value="">Sélectionner une classe</option>
                                <option value="7A">7ème Année A</option>
                                <option value="8B">8ème Année B</option>
                            </select>
                            <label for="presenceDate">Date:</label>
                            <input type="date" id="presenceDate">
                            <p>Marquez les absents:</p>
                            <div id="studentAttendanceList">
                                <p>Sélectionnez une classe pour voir les élèves.</p>
                            </div>
                            <button type="submit" class="btn primary">Enregistrer les présences</button>
                        </form>
                    `;
                    
                    setTimeout(() => {
                        const presenceClassSelect = document.getElementById('presenceClass');
                        if (presenceClassSelect) {
                            presenceClassSelect.addEventListener('change', (e) => {
                                const selectedClassCode = e.target.value;
                                const studentListDiv = document.getElementById('studentAttendanceList');
                                studentListDiv.innerHTML = '';
                                
                                if (selectedClassCode === '7A') {
                                    studentListDiv.innerHTML = `
                                        <p><input type="checkbox" id="absent-1">
                                        <label for="absent-1">John Doe (SK01-E0001-C01-EDU0001-A25-1) - Absent</label></p>
                                        <p><input type="checkbox" id="absent-2">
                                        <label for="absent-2">Alice Smith (SK01-E0001-C01-EDU0002-A25-1) - Absent</label></p>
                                    `;
                                } else if (selectedClassCode === '8B') {
                                    studentListDiv.innerHTML = `
                                        <p><input type="checkbox" id="absent-3">
                                        <label for="absent-3">Bob Brown (SK01-E0001-C02-EDU0003-A25-1) - Absent</label></p>
                                    `;
                                } else {
                                    studentListDiv.innerHTML = '<p>Aucun élève dans cette classe ou classe non trouvée.</p>';
                                }
                            });
                        }
                    }, 0);
                    break;

                case 'ressourcesPedagogiques':
                    detailHtml = `
                        <h4>Ressources Pédagogiques</h4>
                        <p>Uploadez et organisez vos cours, exercices, vidéos et documents pour les rendre accessibles à vos élèves.</p>
                        <form>
                            <label for="resourceTitle">Titre de la ressource:</label>
                            <input type="text" id="resourceTitle" placeholder="Ex: Cours de Math - Algèbre">
                            <label for="resourceFile">Fichier (PDF, Doc, Vidéo...):</label>
                            <input type="file" id="resourceFile">
                            <button type="submit" class="btn primary">Uploader la ressource</button>
                        </form>
                        <h5>Mes ressources UPLOADÉES:</h5>
                        <ul>
                            <li>Cours de Géographie - Climats du Congo (PDF)</li>
                            <li>Vidéo - La Photosynthèse (MP4)</li>
                            <li>Exercices de Français - Conjugaison (DOCX)</li>
                        </ul>
                    `;
                    break;

                case 'communicationEnseignant':
                    detailHtml = `
                        <h4>Communication avec Élèves et Parents</h4>
                        <p>Envoyez des messages, des rappels ou des annonces ciblées à vos élèves ou aux parents de vos classes.</p>
                        <form>
                            <label for="messageRecipient">Destinataire:</label>
                            <select id="messageRecipient">
                                <option value="all">Tous les élèves de mes classes</option>
                                <option value="parents">Tous les parents de mes classes</option>
                                <option value="specific">Un élève spécifique (via matricule)</option>
                            </select>
                            <div id="specificRecipientDiv" style="display: none; margin-top: 10px;">
                                <label for="specificMatricule">Matricule de l'élève:</label>
                                <input type="text" id="specificMatricule" placeholder="Entrez le matricule de l'élève">
                            </div>
                            <label for="messageContent">Votre message:</label>
                            <textarea id="messageContent" rows="5" required></textarea>
                            <button type="submit" class="btn primary">Envoyer le message</button>
                        </form>
                    `;
                    
                    setTimeout(() => {
                        const messageRecipientSelect = document.getElementById('messageRecipient');
                        const specificRecipientDiv = document.getElementById('specificRecipientDiv');
                        if (messageRecipientSelect) {
                            messageRecipientSelect.addEventListener('change', (e) => {
                                if (e.target.value === 'specific') {
                                    specificRecipientDiv.style.display = 'block';
                                } else {
                                    specificRecipientDiv.style.display = 'none';
                                }
                            });
                        }
                    }, 0);
                    break;

                case 'monCalendrierEnseignant':
                    const teacherCalendarEvents = await apiCall(`/schools/${currentLoggedInUser.school_matricule}/calendar`);
                    let calendarHtml = '<h5>Vos Horaires de Cours:</h5><ul>';
                    calendarHtml += `
                        <li>Lundi, 08:00 - 09:00 : Mathématiques (7ème Année A)</li>
                        <li>Mardi, 10:00 - 11:00 : Français (8ème Année B)</li>
                        <li>Jeudi, 14:00 - 15:00 : Sciences (7ème Année A)</li>
                    </ul>`;
                    
                    calendarHtml += '<h5>Événements Scolaires (de l\'école):</h5>';
                    if (teacherCalendarEvents.length === 0) {
                        calendarHtml += '<p>Aucun événement scolaire publié par votre école pour le moment.</p>';
                    } else {
                        teacherCalendarEvents.forEach(event => {
                            calendarHtml += `
                                <p><strong>${event.date}</strong>: ${event.title}</p>
                                ${event.description ? `<small>${event.description}</small>` : ''}
                            `;
                        });
                    }
                    
                    detailHtml = `
                        <h4>Mon Calendrier Scolaire et Mes Horaires</h4>
                        <p>Visualisez les événements importants de l'école (publiés par l'administrateur) et vos propres horaires de cours.</p>
                        ${calendarHtml}
                    `;
                    break;

                case 'supportAideEnseignant':
                    detailHtml = `
                        <h4>Support / Aide</h4>
                        <p>Contactez l'équipe EduCongo pour toute question technique ou pédagogique. Nous sommes là pour vous aider !</p>
                        <p><strong>Email:</strong> support.enseignant@educongo.com</p>
                        <p><strong>Téléphone:</strong> +243 890 123 456</p>
                        <button class="btn primary">Envoyer une demande de support</button>
                    `;
                    break;

                default:
                    detailHtml = `<h3>Fonctionnalité en cours de développement</h3><p>Les informations pour cette section ne sont pas encore disponibles. Merci de votre patience !</p>`;
            }
        } catch (error) {
            detailHtml = `<p>Erreur lors du chargement: ${error.message}</p>`;
        }

        teacherFeatureDetail.innerHTML = `
            <h3>${dashboardTeacherItems.find(item => item.getAttribute('data-feature') === feature).querySelector('h3').textContent}</h3>
            ${detailHtml}
            <button id="btnRetourTeacherDashboard" class="btn secondary" style="margin-top: 20px;">Retour au Tableau de bord</button>
        `;

        document.getElementById('btnRetourTeacherDashboard').addEventListener('click', () => {
            teacherFeatureDetail.classList.remove('active');
            setTimeout(() => {
                teacherFeatureDetail.style.display = 'none';
                teacherDashboardGrid.style.display = 'grid';
                teacherProfilePic.style.display = 'block';
                teacherUserName.style.display = 'inline-block';
            }, 500);
        });
    }

    btnDeconnexionTeacher.addEventListener('click', () => {
        currentLoggedInUser = null;
        hasAcceptedPolicy = false;
        showSection(accueilSection);
    });

    // --- Tableau de Bord Super-Admin ---
    async function loadSuperAdminDashboard() {
        showSection(superAdminDashboard);
        document.getElementById('superAdminName').textContent = currentLoggedInUser.nom || 'Super Admin';
        superAdminFeatureDetail.style.display = 'none';
        superAdminFeatureDetail.classList.remove('active');
        document.querySelector('#superAdminDashboard .dashboard-grid').style.display = 'grid';
    }

    superAdminDashboardItems.forEach(item => {
        item.addEventListener('click', () => {
            const feature = item.getAttribute('data-feature');
            displaySuperAdminFeatureDetail(feature);
        });
    });

    async function displaySuperAdminFeatureDetail(feature) {
        document.querySelector('#superAdminDashboard .dashboard-grid').style.display = 'none';
        superAdminFeatureDetail.style.display = 'block';
        superAdminFeatureDetail.classList.add('active');

        let detailHtml = '';

        try {
            switch (feature) {
                case 'gestionUtilisateurs':
                    const users = await apiCall('/admin/users');
                    let usersHtml = '<h4>Utilisateurs</h4>';
                    
                    if (users.length === 0) {
                        usersHtml += '<p>Aucun utilisateur.</p>';
                    } else {
                        users.forEach(user => {
                            usersHtml += `
                                <p><strong>${user.nom} ${user.prenom}</strong> (${user.role}) - ${user.matricule} - ${user.is_active ? 'Actif' : 'Inactif'}</p>
                            `;
                        });
                    }
                    
                    detailHtml = `
                        <h3>👥 Gestion des utilisateurs</h3>
                        <p>Créer, modifier, supprimer les comptes (Admins école, Enseignants, Élèves).</p>
                        ${usersHtml}
                        <div style="margin-top: 20px;">
                            <button class="btn primary">Créer un nouvel utilisateur</button>
                            <button class="btn secondary">Voir la liste complète des utilisateurs</button>
                        </div>
                    `;
                    break;

                case 'gestionEcoles':
                    const schools = await apiCall('/admin/schools');
                    let schoolsHtml = '<h4>Écoles</h4>';
                    
                    if (schools.length === 0) {
                        schoolsHtml += '<p>Aucune école.</p>';
                    } else {
                        schools.forEach(school => {
                            schoolsHtml += `
                                <p><strong>${school.nom}</strong> - ${school.matricule} - ${school.adresse || 'Adresse non définie'}</p>
                            `;
                        });
                    }
                    
                    detailHtml = `
                        <h3>🏫 Gestion des écoles</h3>
                        <p>Créer, valider, suivre et désactiver les écoles.</p>
                        ${schoolsHtml}
                        <div style="margin-top: 20px;">
                            <button class="btn primary">Ajouter une nouvelle école</button>
                            <button class="btn secondary">Gérer les écoles existantes</button>
                            <button class="btn primary" onclick="window.open('/admin/settings', '_blank')">Configuration Système</button>
                        </div>
                    `;
                    break;

                case 'suiviGeneral':
                    const stats = await apiCall('/admin/stats');
                    detailHtml = `
                        <h3>📈 Suivi général & Statistiques</h3>
                        <p>Vue d'ensemble de la plateforme, rapports d'activité.</p>
                        <div class="stats-grid">
                            <div class="stat-card">
                                <div class="stat-value">${stats.total_users}</div>
                                <div class="stat-label">Utilisateurs totaux</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">${stats.total_students}</div>
                                <div class="stat-label">Élèves</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">${stats.total_teachers}</div>
                                <div class="stat-label">Enseignants</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">${stats.total_schools}</div>
                                <div class="stat-label">Écoles</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">${stats.active_users}</div>
                                <div class="stat-label">Utilisateurs actifs</div>
                            </div>
                            <div class="stat-card">
                                <div class="stat-value">${stats.users_by_role.school_admins}</div>
                                <div class="stat-label">Admins école</div>
                            </div>
                        </div>
                        <button class="btn primary" style="margin-top: 20px;">Voir les rapports détaillés</button>
                    `;
                    break;

                case 'gestionAcademique':
                    detailHtml = `
                        <h3>📚 Gestion académique</h3>
                        <p>Définir et gérer les années scolaires, les différentes filières d'études, les niveaux de classe et les matières enseignées à l'échelle de la plateforme.</p>
                        <p><strong>Configuration actuelle:</strong></p>
                        <ul>
                            <li>Années scolaires configurées: 2024-2025</li>
                            <li>Filières: Pédagogie, Scientifique, Commerciale</li>
                            <li>Niveaux: Primaire (1-6), Secondaire (7-12)</li>
                            <li>Matières principales: Mathématiques, Français, Anglais, Histoire, Géographie, Sciences</li>
                        </ul>
                        <button class="btn primary">Gérer les paramètres académiques</button>
                    `;
                    break;

                case 'communicationNotifications':
                    detailHtml = `
                        <h3>✉️ Communication & Notifications</h3>
                        <p>Envoyer des messages ou des notifications par SMS/email à l'ensemble des écoles ou à des groupes d'utilisateurs spécifiques sur la plateforme.</p>
                        <form>
                            <label for="superAdminMessageTarget">Cible:</label>
                            <select id="superAdminMessageTarget">
                                <option value="all_users">Tous les utilisateurs</option>
                                <option value="all_schools">Toutes les écoles</option>
                                <option value="all_students">Tous les élèves</option>
                                <option value="all_teachers">Tous les enseignants</option>
                                <option value="all_admins">Tous les administrateurs</option>
                            </select>
                            <label for="superAdminMessageContent">Message:</label>
                            <textarea id="superAdminMessageContent" rows="5" required></textarea>
                            <button type="submit" class="btn primary">Envoyer le message</button>
                        </form>
                    `;
                    break;

                case 'securiteParametres':
                    detailHtml = `
                        <h3>🔒 Sécurité et Paramètres</h3>
                        <p>Consulter le journal des connexions (logs) pour surveiller l'activité, gérer les permissions détaillées des rôles, et effectuer des sauvegardes/restaurations de la base de données.</p>
                        <div style="margin-top: 20px;">
                            <button class="btn secondary">Consulter les logs</button>
                            <button class="btn secondary">Gérer les permissions</button>
                            <button class="btn primary">Sauvegarder les données</button>
                            <button class="btn secondary">Configurer la sécurité</button>
                        </div>
                    `;
                    break;

                case 'gestionPaiements':
                    detailHtml = `
                        <h3>💳 Gestion des Paiements</h3>
                        <p>Suivre les paiements et abonnements des utilisateurs et des écoles via les intégrations (Airtel Money, M-Pesa, etc.). Gérer la facturation des services payants.</p>
                        <p><strong>Statistiques financières:</strong></p>
                        <ul>
                            <li>Revenus totaux ce mois: 1$ USD / 3000 FC</li>
                            <li>Transactions totales: 1</li>
                            <li>Écoles abonnées: 1</li>
                            <li>Taux de conversion: 100%</li>
                        </ul>
                        <button class="btn primary">Voir l'historique des paiements</button>
                        <button class="btn secondary">Configurer les méthodes de paiement</button>
                    `;
                    break;

                default:
                    detailHtml = `<h3>Fonctionnalité en cours de développement</h3><p>Les informations pour cette section ne sont pas encore disponibles. Merci de votre patience !</p>`;
            }
        } catch (error) {
            detailHtml = `<p>Erreur lors du chargement: ${error.message}</p>`;
        }

        superAdminFeatureDetail.innerHTML = `
            <h3>${superAdminDashboardItems.find(item => item.getAttribute('data-feature') === feature).querySelector('h3').textContent}</h3>
            ${detailHtml}
            <button id="btnRetourSuperAdminDashboard" class="btn secondary" style="margin-top: 20px;">Retour au Tableau de bord</button>
        `;

        document.getElementById('btnRetourSuperAdminDashboard').addEventListener('click', () => {
            superAdminFeatureDetail.classList.remove('active');
            setTimeout(() => {
                superAdminFeatureDetail.style.display = 'none';
                document.querySelector('#superAdminDashboard .dashboard-grid').style.display = 'grid';
            }, 500);
        });
    }

    btnDeconnexionSuperAdmin.addEventListener('click', () => {
        currentLoggedInUser = null;
        hasAcceptedPolicy = false;
        showSection(accueilSection);
    });

    // Initialisation
    showSection(accueilSection);
});