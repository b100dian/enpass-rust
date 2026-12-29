use qmetaobject::prelude::*;
#[cfg(feature = "sailfishos")]
use sailors::sailfishapp::QmlApp;

mod session;
mod vaults;

pub struct App {
    vaults: QObjectBox<vaults::VaultModel>,
    session: QObjectBox<session::Session>,
}

impl Default for App {
    fn default() -> App {
        App {
            vaults: QObjectBox::new(vaults::VaultModel::default()),
            session: QObjectBox::new(session::Session::default()),
        }
    }
}

macro_rules! cstr {
    ($s:expr) => {
        &std::ffi::CString::new($s).unwrap() as &std::ffi::CStr
    };
}

impl App {
    pub async fn run(self) -> anyhow::Result<()> {
        let uri = cstr!("ro.vlagged.enpass");
        // qml_register_type::<vault::Directory>(uri, 1, 0, cstr!("Directory"));

        loop {
            let duration = {
                log::trace!("Update triggered");
                let vaults = self.vaults.pinned();
                vaults::VaultModel::refresh(vaults).await?;

                if vaults.borrow().is_empty() {
                    log::trace!("No vaults, refreshing quickly");
                    tokio::time::Duration::from_secs(2)
                } else {
                    log::trace!("Refreshing vaults");
                    tokio::time::Duration::from_secs(15)
                }
            };
            tokio::time::sleep(duration).await;
        }
    }
}

fn main() -> anyhow::Result<()> {
    flexi_logger::Logger::try_with_env_or_str("info")?.start()?;
    let state = App::default();

    #[cfg(feature = "sailfishos")]
    {
        let mut app = QmlApp::application("harbour-enpass".into());
        let version: QString = env!("CARGO_PKG_VERSION").into();
        app.set_title("Enpass".into());
        app.set_application_version(version.clone());
        // app.install_default_translator().unwrap();
        app.set_source(QmlApp::path_to("qml/harbour-enpass.qml".into()));

        app.set_object_property("vaults".into(), state.vaults.pinned());
        app.set_object_property("session".into(), state.session.pinned());
        app.show_full_screen();

        qmeta_async::run(|| {
            qmeta_async::with_executor(|| {
                tokio::task::spawn_local(async { state.run().await.expect("application running") });
            });
            app.exec()
        })
        .unwrap()
    }
    #[cfg(not(feature = "sailfishos"))]
    {
        // Make rustc warnings happy
        drop(state);
    }
    Ok(())
}
