use std::cell::RefCell;

use enpass::lite::{vault::Vault, vaultcommand::VaultCommand};
use qmetaobject::{prelude::*, SimpleListItem, SimpleListModel};

#[derive(Default, SimpleListItem)]
pub struct Item {
    pub item_id: i32,
    pub title: String,
}

#[derive(Default, SimpleListItem)]
pub struct Field {
    pub key: String,
    pub value: String,
}

/// The unlocked vault, exposed to QML.
#[derive(QObject, Default)]
pub struct Session {
    base: qt_base_class!(trait QObject),
    items: qt_property!(RefCell<SimpleListModel<Item>>; CONST),
    fields: qt_property!(RefCell<SimpleListModel<Field>>; CONST),
    unlock: qt_method!(fn(&mut self, path: String, password: String) -> bool),
    // Fills in the fields
    open_item: qt_method!(fn(&mut self, id: i32) -> bool),
    // The connection reads from the Vault's memory map, so it has to be dropped first.
    open: Option<(VaultCommand, Vault)>,
}

impl Session {
    fn unlock(&mut self, path: String, password: String) -> bool {
        match Self::try_unlock(path, password) {
            Ok((command, vault, items)) => {
                self.open = Some((command, vault));
                self.items.borrow_mut().reset_data(items);
                true
            }
            Err(e) => {
                log::error!("Could not unlock the vault: {:?}", e);
                false
            }
        }
    }

    fn try_unlock(
        path: String,
        password: String,
    ) -> anyhow::Result<(VaultCommand, Vault, Vec<Item>)> {
        let mut vault = Vault::new(path.into())?;
        let command = VaultCommand::new(vault.login(password.as_bytes())?);
        // A wrong password only shows up at the first query.
        let mut items: Vec<Item> = command
            .list()?
            .into_iter()
            .map(|item| Item {
                item_id: item.id,
                title: item.title,
            })
            .collect();
        items.sort_by_key(|item| item.title.to_lowercase());
        Ok((command, vault, items))
    }

    fn open_item(&mut self, id: i32) -> bool {
        let Some((command, _)) = &self.open else {
            return false;
        };
        match command.dump(&(id as u32)) {
            Ok(dump) => {
                let fields = dump
                    .into_iter()
                    .map(|kv| Field {
                        // "SEED => 123456", or only the seed if it can't be decoded: never show it
                        value: match (kv.key.as_str(), kv.value.split_once(" => ")) {
                            ("totp", Some((_, code))) => code.to_string(),
                            ("totp", None) => "unsupported".to_string(),
                            _ => kv.value,
                        },
                        key: kv.key,
                    })
                    .collect();
                self.fields.borrow_mut().reset_data(fields);
                true
            }
            Err(e) => {
                log::error!("Could not open item {}: {:?}", id, e);
                false
            }
        }
    }
}
