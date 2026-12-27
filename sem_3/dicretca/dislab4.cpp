
#include <iostream>
#include <vector>
#include <string>
#include <clocale>
#include <windows.h>

using namespace std;
// Структура для хранения одной булевой функции
struct Func {
    int n;              // Количество переменных
    vector<int> val;    // Вектор значений функции
};

// Проверка класса T0: сохраняет ноль
bool isT0(const Func& f) {
    return f.val[0] == 0;
}

// Проверка класса T1: сохраняет единицу
bool isT1(const Func& f) {
    return f.val.back() == 1;
}

// Проверка класса S: самодвойственная функция
bool isS(const Func& f) {
    int len = f.val.size();

    for (int i = 0; i < len; i++) {
        if (f.val[i] == f.val[len - 1 - i]) {
            return false;
        }
    }

    return true;
}

// Проверка класса M: монотонная функция
bool isM(const Func& f) {
    int len = f.val.size();

    for (int i = 0; i < len; i++) {
        for (int j = 0; j < len; j++) {

            // Проверяем, что все единицы набора i
            // присутствуют в наборе j
            if ((i & j) == i) {

                // Если функция убывает с 1 до 0,
                // она не является монотонной
                if (f.val[i] > f.val[j]) {
                    return false;
                }
            }
        }
    }

    return true;
}

// Проверка класса L: линейная функция
// Используется полином Жегалкина
bool isL(const Func& f) {
    int len = f.val.size();

    vector<int> a = f.val;

    // Находим коэффициенты полинома Жегалкина
    for (int k = 0; k < f.n; k++) {
        for (int i = 0; i < len; i++) {

            if (i & (1 << k)) {
                a[i] = a[i] ^ a[i ^ (1 << k)];
            }
        }
    }

    // Проверяем коэффициенты при произведениях
    // двух и более переменных
    for (int i = 0; i < len; i++) {

        int kolvo = 0;
        int x = i;

        while (x > 0) {
            kolvo += x & 1;
            x = x >> 1;
        }

        if (kolvo >= 2 && a[i] == 1) {
            return false;
        }
    }

    return true;
}

// Ввод одной функции
Func inputFunc(int nomer) {
    Func f;

    cout << "\nВведите количество переменных функции "
         << nomer << " (1..3): ";

    cin >> f.n;

    while (f.n < 1 || f.n > 3) {
        cout << "Ошибка! Введите число от 1 до 3: ";
        cin >> f.n;
    }

    // Количество значений равно 2 в степени n
    int len = 1 << f.n;

    string s;

    cout << "Введите вектор функции (" << len
         << " символов без пробелов): ";

    cin >> s;

    // Проверяем длину и правильность символов
    bool pravilno = true;

    while (true) {
        pravilno = true;

        if ((int)s.length() != len) {
            pravilno = false;
        }
        else {
            for (int i = 0; i < len; i++) {
                if (s[i] != '0' && s[i] != '1') {
                    pravilno = false;
                    break;
                }
            }
        }

        if (pravilno) {
            break;
        }

        cout << "Ошибка! Нужно ввести ровно "
             << len << " символов (только 0 и 1). Повторите: ";

        cin >> s;
    }

    // Переводим строку в массив чисел
    for (int i = 0; i < len; i++) {
        f.val.push_back(s[i] - '0');
    }

    return f;
}

// Проверка полноты системы
bool isComplete(const vector<Func>& sys) {
    if (sys.empty()) {
        return false;
    }
    bool allT0 = true;
    bool allT1 = true;
    bool allS = true;
    bool allM = true;
    bool allL = true;

    for (int i = 0; i < (int)sys.size(); i++) {

        if (!isT0(sys[i])) allT0 = false;
        if (!isT1(sys[i])) allT1 = false;
        if (!isS(sys[i]))  allS = false;
        if (!isM(sys[i]))  allM = false;
        if (!isL(sys[i]))  allL = false;
    }

    // Если все функции находятся хотя бы в одном
    // из пяти классов, система неполная
    if (allT0 || allT1 || allS || allM || allL) {
        return false;
    }

    return true;
}

// Вывод введённых функций
void printFunctions(const vector<Func>& sys) {

    cout << "\n========== ВВЕДЕННЫЕ ФУНКЦИИ ==========\n";

    for (int i = 0; i < (int)sys.size(); i++) {

        cout << "f" << i + 1 << " ("
             << sys[i].n << " перем.): ";

        for (int j = 0; j < (int)sys[i].val.size(); j++) {
            cout << sys[i].val[j];
        }

        cout << "\n";
    }
}

// Вывод матрицы принадлежности классам
void printMatrix(const vector<Func>& sys) {

    cout << "\n========== МАТРИЦА ПРИНАДЛЕЖНОСТИ ==========\n";

    cout << "Функция\tT0\tT1\tS\tM\tL\n";

    for (int i = 0; i < (int)sys.size(); i++) {

        cout << "f" << i + 1 << "\t";

        cout << (isT0(sys[i]) ? "+" : "-") << "\t";
        cout << (isT1(sys[i]) ? "+" : "-") << "\t";
        cout << (isS(sys[i])  ? "+" : "-") << "\t";
        cout << (isM(sys[i])  ? "+" : "-") << "\t";
        cout << (isL(sys[i])  ? "+" : "-") << "\n";
    }
}

// Главная функция программы
int main() {
    SetConsoleOutputCP(CP_UTF8);
    SetConsoleCP(CP_UTF8);
    while (true) {

        int m;

        cout << "\n====================================\n";
        cout << "ОПРЕДЕЛЕНИЕ ПОЛНОТЫ СИСТЕМЫ ФУНКЦИЙ\n";
        cout << "====================================\n";

        cout << "\nВведите количество функций в системе (1..4).";
        cout << "\nДля выхода введите 0: ";

        cin >> m;

        // Проверка выхода из программы
        if (m == 0) {
            cout << "\nПрограмма завершена.\n";
            break;
        }

        // Проверка количества функций
        while (m < 1 || m > 4) {
            cout << "Ошибка! Введите число от 1 до 4 (или 0 для выхода): ";
            cin >> m;

            if (m == 0) {
                break;
            }
        }

        if (m == 0) {
            cout << "\nПрограмма завершена.\n";
            break;
        }

        vector<Func> sys;

        // Ввод функций
        for (int i = 0; i < m; i++) {

            cout << "\n---------- ФУНКЦИЯ "
                 << i + 1 << " ----------\n";

            sys.push_back(inputFunc(i + 1));
        }

        // Вывод введённых функций
        printFunctions(sys);

        // Вывод матрицы принадлежности
        printMatrix(sys);

        // Проверка полноты
        bool complete = isComplete(sys);

        cout << "\n========== РЕЗУЛЬТАТ ==========\n";

        if (!complete) {

            cout << "Система НЕПОЛНАЯ.\n";
            cout << "Система НЕ является базисом.\n";
        }
        else {

            cout << "Система ПОЛНАЯ.\n";

            bool basis = true;

            // Проверяем удаление каждой функции
            for (int i = 0; i < m; i++) {

                vector<Func> sub;

                // Создаём новую систему без функции i
                for (int j = 0; j < m; j++) {

                    if (j != i) {
                        sub.push_back(sys[j]);
                    }
                }

                // Проверяем полноту системы без этой функции
                if (isComplete(sub)) {

                    basis = false;

                    cout << "Можно убрать функцию f" << i + 1
                         << " — система останется полной.\n";
                }
            }

            // Вывод результата проверки базиса
            if (basis) {

                cout << "Система ЯВЛЯЕТСЯ БАЗИСОМ.\n";
                cout << "Удаление любой функции нарушает полноту.\n";
            }
            else {

                cout << "Система НЕ является базисом.\n";
            }
        }
    }

    return 0;
}