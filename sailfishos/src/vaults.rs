use qmetaobject::{qt_base_class, QAbstractListModel, QObject, QObjectPinned};
use qttypes::{QByteArray, QModelIndex, QString, QVariant};

struct Vault {
    name: String,
    description: String,
    path: String,
}

#[derive(QObject, Default)]
pub struct VaultModel {
    base: qt_base_class!(trait QAbstractListModel),
    vaults: Vec<Vault>,
}

impl VaultModel {
    pub fn is_empty(&self) -> bool {
        self.vaults.is_empty()
    }

    pub async fn refresh(_this: QObjectPinned<'_, Self>) -> anyhow::Result<()> {
        Ok(())
    }
}

impl QAbstractListModel for VaultModel {
    fn row_count(&self) -> i32 {
        self.vaults.len() as _
    }

    fn data(&self, index: QModelIndex, role: i32) -> QVariant {
        let vault = self.vaults.get(index.row() as usize).unwrap();
        match role {
            0 => QString::from(vault.name.as_str()).into(),
            1 => QString::from(vault.description.as_str()).into(),
            2 => QString::from(vault.path.to_string().as_str()).into(),
            _ => unreachable!(),
        }
    }

    fn role_names(&self) -> std::collections::HashMap<i32, QByteArray> {
        ["name", "description", "identifier"]
            .iter()
            .enumerate()
            .map(|(i, x)| (i as i32, QByteArray::from(*x)))
            .collect()
    }
}
