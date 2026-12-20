/**
 * @author Luuxis
 * Luuxis License v1.0 (voir fichier LICENSE pour les détails en FR/EN)
 */
const { AZauth, Mojang } = require('minecraft-java-core');
const { ipcRenderer } = require('electron');

import { popup, database, changePanel, accountSelect, addAccount, config, setStatus } from '../utils.js';

class Login {
    static id = "login";
    async init(config) {
        this.config = config;
        this.db = new database();

        if (this.config.online === 'both') {
            // Copixts Co.: premium (Microsoft) y no premium en la misma pantalla
            this.getMicrosoft();
            this.getCrack(true);
        } else if (typeof this.config.online == 'boolean') {
            this.config.online ? this.getMicrosoft() : this.getCrack()
        } else if (typeof this.config.online == 'string') {
            if (this.config.online.match(/^(http|https):\/\/[^ "]+$/)) {
                this.getAZauth();
            }
        }
        
        document.querySelector('.cancel-home').addEventListener('click', () => {
            document.querySelector('.cancel-home').style.display = 'none'
            changePanel('settings')
        })
    }

    async getMicrosoft() {
        console.log('Initializing Microsoft login...');
        let popupLogin = new popup();
        let loginHome = document.querySelector('.login-home');
        let microsoftBtn = document.querySelector('.connect-home');
        loginHome.style.display = 'block';

        // Copixts Co.: sin esta protección, un doble clic abría dos inicios de sesión de Microsoft a la vez,
        // que se pisaban las cookies ("contextID ... did not have a matching cookie"). Ahora solo hay uno.
        let loginEnCurso = false;

        microsoftBtn.addEventListener("click", () => {
            if (loginEnCurso) return;
            loginEnCurso = true;
            microsoftBtn.disabled = true;

            popupLogin.openPopup({
                title: 'Conectando',
                content: 'Espera un momento...',
                color: 'var(--color)'
            });

            ipcRenderer.invoke('Microsoft-window', this.config.client_id).then(async account_connect => {
                if (account_connect == 'cancel' || !account_connect) {
                    popupLogin.closePopup();
                    return;
                } else if (account_connect.error) {
                    // Copixts Co.: Microsoft/Xbox respondió con error: avisar en vez de guardar una cuenta rota
                    popupLogin.openPopup({
                        title: 'Error',
                        content: account_connect.errorType == 'network'
                            ? 'No se pudo conectar con Microsoft. Revisa tu internet y vuelve a intentar.'
                            : `Microsoft no aceptó el inicio de sesión (${account_connect.error}). ¿La cuenta tiene Minecraft Java comprado?`,
                        options: true
                    });
                    return;
                } else {
                    await this.saveData(account_connect)
                    popupLogin.closePopup();
                }

            }).catch(err => {
                popupLogin.openPopup({
                    title: 'Error',
                    content: String(err?.message || err).replace(/^Error invoking remote method '[^']+': (Error: )?/, ''),
                    options: true
                });
            }).finally(() => {
                // Copixts Co.: al terminar (bien o con error) el botón vuelve a estar disponible
                loginEnCurso = false;
                microsoftBtn.disabled = false;
            });
        })
    }

    async getCrack(withMicrosoft = false) {
        console.log('Initializing offline login...');
        let popupLogin = new popup();
        let loginOffline = document.querySelector('.login-offline');
        let loginHome = document.querySelector('.login-home');

        let emailOffline = document.querySelector('.email-offline');
        let connectOffline = document.querySelector('.connect-offline');

        if (withMicrosoft) {
            // Botón "Jugar sin premium" en la pantalla principal y "Volver" en la de nombre
            let goOffline = document.querySelector('.connect-go-offline');
            let backBtn = document.querySelector('.cancel-offline');
            goOffline.style.display = 'block';
            backBtn.style.display = 'block';
            goOffline.addEventListener('click', () => {
                loginHome.style.display = 'none';
                loginOffline.style.display = 'block';
                emailOffline.focus();
            });
            backBtn.addEventListener('click', () => {
                loginOffline.style.display = 'none';
                loginHome.style.display = 'block';
            });
        } else {
            loginOffline.style.display = 'block';
        }

        emailOffline.addEventListener('keydown', e => {
            if (e.key === 'Enter') connectOffline.click();
        });

        connectOffline.addEventListener('click', async () => {
            emailOffline.value = emailOffline.value.trim();
            if (!/^[A-Za-z0-9_]{3,16}$/.test(emailOffline.value)) {
                popupLogin.openPopup({
                    title: 'Nombre no válido',
                    content: 'Usa de 3 a 16 caracteres: letras, números o guion bajo (_), sin espacios ni tildes.',
                    options: true
                });
                return;
            }

            let MojangConnect = await Mojang.login(emailOffline.value);

            if (MojangConnect.error) {
                popupLogin.openPopup({
                    title: 'Error',
                    content: MojangConnect.message,
                    options: true
                });
                return;
            }
            await this.saveData(MojangConnect)
            popupLogin.closePopup();
        });
    }

    async getAZauth() {
        console.log('Initializing AZauth login...');
        let AZauthClient = new AZauth(this.config.online);
        let PopupLogin = new popup();
        let loginAZauth = document.querySelector('.login-AZauth');
        let loginAZauthA2F = document.querySelector('.login-AZauth-A2F');

        let AZauthEmail = document.querySelector('.email-AZauth');
        let AZauthPassword = document.querySelector('.password-AZauth');
        let AZauthA2F = document.querySelector('.A2F-AZauth');
        let connectAZauthA2F = document.querySelector('.connect-AZauth-A2F');
        let AZauthConnectBTN = document.querySelector('.connect-AZauth');
        let AZauthCancelA2F = document.querySelector('.cancel-AZauth-A2F');

        loginAZauth.style.display = 'block';

        AZauthConnectBTN.addEventListener('click', async () => {
            PopupLogin.openPopup({
                title: 'Conectando...',
                content: 'Espera un momento...',
                color: 'var(--color)'
            });

            if (AZauthEmail.value == '' || AZauthPassword.value == '') {
                PopupLogin.openPopup({
                    title: 'Error',
                    content: 'Completa todos los campos.',
                    options: true
                });
                return;
            }

            let AZauthConnect = await AZauthClient.login(AZauthEmail.value, AZauthPassword.value);

            if (AZauthConnect.error) {
                PopupLogin.openPopup({
                    title: 'Error',
                    content: AZauthConnect.message,
                    options: true
                });
                return;
            } else if (AZauthConnect.A2F) {
                loginAZauthA2F.style.display = 'block';
                loginAZauth.style.display = 'none';
                PopupLogin.closePopup();

                AZauthCancelA2F.addEventListener('click', () => {
                    loginAZauthA2F.style.display = 'none';
                    loginAZauth.style.display = 'block';
                });

                connectAZauthA2F.addEventListener('click', async () => {
                    PopupLogin.openPopup({
                        title: 'Conectando...',
                        content: 'Espera un momento...',
                        color: 'var(--color)'
                    });

                    if (AZauthA2F.value == '') {
                        PopupLogin.openPopup({
                            title: 'Error',
                            content: 'Escribe el código de verificación.',
                            options: true
                        });
                        return;
                    }

                    AZauthConnect = await AZauthClient.login(AZauthEmail.value, AZauthPassword.value, AZauthA2F.value);

                    if (AZauthConnect.error) {
                        PopupLogin.openPopup({
                            title: 'Error',
                            content: AZauthConnect.message,
                            options: true
                        });
                        return;
                    }

                    await this.saveData(AZauthConnect)
                    PopupLogin.closePopup();
                });
            } else if (!AZauthConnect.A2F) {
                await this.saveData(AZauthConnect)
                PopupLogin.closePopup();
            }
        });
    }

    async saveData(connectionData) {
        let configClient = await this.db.readData('configClient');
        let account = await this.db.createData('accounts', connectionData)
        let instanceSelect = configClient.instance_select
        let instancesList = await config.getInstanceList()
        configClient.account_selected = account.ID;

        for (let instance of instancesList) {
            if (instance.whitelistActive) {
                let whitelist = instance.whitelist.find(whitelist => whitelist == account.name)
                if (whitelist !== account.name) {
                    if (instance.name == instanceSelect) {
                        let newInstanceSelect = instancesList.find(i => i.whitelistActive == false)
                        configClient.instance_select = newInstanceSelect.name
                        await setStatus(newInstanceSelect.status)
                    }
                }
            }
        }

        await this.db.updateData('configClient', configClient);
        await addAccount(account);
        await accountSelect(account);
        changePanel('home');
    }
}
export default Login;