#подключаем библиотеку для работы с массивами
import numpy as np

#базовый класс, от которого создаются остальные слои нейросети
class Module(object):
    #создаём основные переменные слоя
    def __init__(self):
        self.output = None  #результат прямого прохода
        self.gradInput = None  #градиент входных данных
        self.training = True  #режим обучения включён
    #передаём входные данные в метод прямого прохода
    def forward(self, input):
        return self.updateOutput(input)
    #выполняем обратный проход и вычисляем градиенты
    def backward(self, input, gradOutput):
        self.updateGradInput(input, gradOutput)
        self.accGradParameters(input, gradOutput)
        return self.gradInput
    #метод прямого прохода, который переопределяется в дочерних классах
    def updateOutput(self, input):
        pass
    #метод вычисления градиента входных данных, который переопределяется в дочерних классах
    def updateGradInput(self, input, gradOutput):
        pass
    #метод накопления градиентов параметров
    def accGradParameters(self, input, gradOutput):
        pass
    #обнуляем градиенты параметров
    def zeroGradParameters(self):
        pass
    #возвращаем параметры слоя
    def getParameters(self):
        return []
    #возвращаем градиенты параметров
    def getGradParameters(self):
        return []
    #включаем режим обучения
    def train(self):
        self.training = True
    #включаем режим проверки нейросети
    def evaluate(self):
        self.training = False
    #возвращаем название класса
    def __repr__(self):
        return "Module"


#класс для последовательного объединения слоёв нейросети
class Sequential(Module):

    #создаём список для хранения слоёв
    def __init__(self):
        super(Sequential, self).__init__()
        self.modules = []

    #добавляем новый слой в нейросеть
    def add(self, module):
        self.modules.append(module)

    #выполняем прямой проход через все слои по порядку
    def updateOutput(self, input):
        y = input
        for m in self.modules:
            y = m.forward(y)
        self.output = y
        return self.output

    #выполняем обратный проход через слои в обратном порядке
    def backward(self, input, gradOutput):
        #сохраняем входные данные и результаты каждого слоя
        t = []
        y = input
        t.append(y)
        for m in self.modules:
            y = m.forward(y)
            t.append(y)
        #передаём градиенты от последнего слоя к первому
        y = gradOutput
        for i in range(len(self.modules)):
            k = len(self.modules) - i - 1
            y = self.modules[k].backward(t[k], y)
        self.gradInput = y
        return self.gradInput

    #обнуляем градиенты параметров всех слоёв
    def zeroGradParameters(self):
        for module in self.modules:
            module.zeroGradParameters()
    #собираем параметры всех слоёв
    def getParameters(self):
        return [x.getParameters() for x in self.modules]
    #собираем градиенты параметров всех слоёв
    def getGradParameters(self):
        return [x.getGradParameters() for x in self.modules]
    #возвращаем названия всех слоёв
    def __repr__(self):
        string = "".join([str(x) + '\n' for x in self.modules])
        return string
    #позволяем обращаться к слою по его номеру
    def __getitem__(self, x):
        return self.modules.__getitem__(x)
    #включаем режим обучения для всех слоёв
    def train(self):
        self.training = True
        for module in self.modules:
            module.train()

    #включаем режим проверки для всех слоёв
    def evaluate(self):
        self.training = False
        for module in self.modules:
            module.evaluate()

#создаём класс линейного слоя для преобразования входных данных.
class Linear(Module):
    #n_in — количество входных значений, n_out — количество выходных.
    def __init__(self, n_in, n_out):
        #подключаем настройки базового класса Module.
        super(Linear, self).__init__()
        #вычисляем диапазон для случайной начальной настройки весов.
        stdv = 1. / np.sqrt(n_in)

        #создаём матрицу случайных весов для входных и выходных значений.
        self.W = np.random.uniform(-stdv, stdv, size=(n_out, n_in))
        #создаём случайные смещения для каждого выходного значения.
        self.b = np.random.uniform(-stdv, stdv, size=n_out)

        #создаём массивы нулей для накопления градиентов весов и смещений.
        self.gradW = np.zeros_like(self.W)
        self.gradb = np.zeros_like(self.b)

    #прямой проход: получаем входные данные и вычисляем результат слоя.
    def updateOutput(self, input):
        #умножаем входные данные на веса и прибавляем смещения.
        self.output = np.dot(input, self.W.T) + self.b
        return self.output

    #обратный проход: получаем градиенты от следующего слоя.
    def updateGradInput(self, input, gradOutput):
        #вычисляем градиенты входных данных и передаём их предыдущему слою.
        self.gradInput = np.dot(gradOutput, self.W)
        return self.gradInput

    #вычисляем, как веса и смещения влияют на ошибку нейросети.
    def accGradParameters(self, input, gradOutput):
        #вычисляем и накапливаем градиенты весов.
        self.gradW += np.dot(gradOutput.T, input)
        #вычисляем и накапливаем градиенты смещений.
        self.gradb += np.sum(gradOutput, axis=0)

    #обнуляем накопленные градиенты перед новым шагом обучения.
    def zeroGradParameters(self):
        self.gradW.fill(0)
        self.gradb.fill(0)

    #возвращаем веса и смещения, которые настраиваются при обучении.
    def getParameters(self):
        return [self.W, self.b]

    #возвращаем градиенты весов и смещений.
    def getGradParameters(self):
        return [self.gradW, self.gradb]

    #формируем название слоя с количеством входных и выходных значений.
    def __repr__(self):
        #получаем размеры матрицы весов.
        s = self.W.shape
        return 'Linear %d -> %d' % (s[1], s[0])

#блок преобразует значения в вероятности
#сумма вероятностей должна=1
#создаём класс SoftMax для преобразования выходных значений в вероятности.
class SoftMax(Module):
    #создаём слой и подключаем конструктор базового класса.
    def __init__(self):
        super(SoftMax, self).__init__()
    #выполняем прямой проход и вычисляем вероятности.
    def updateOutput(self, input):
        #вычитаем максимальное значение в каждой строке для устойчивости вычислений.
        self.output = input - input.max(axis=1, keepdims=True)
        #возводим полученные значения в экспоненту.
        self.output = np.exp(self.output)
        #делим каждое значение на сумму в своей строке, чтобы получить вероятности.
        self.output = self.output / self.output.sum(axis=1, keepdims=True)
        #возвращаем полученные вероятности.
        return self.output
    #выполняем обратный проход и вычисляем градиенты входных данных.
    def updateGradInput(self, input, gradOutput):
        #рассчитываем градиент с учётом полученных вероятностей.
        self.gradInput = self.output * (
            gradOutput - np.sum(gradOutput * self.output, axis=1, keepdims=True)
        )
        #возвращаем градиенты для предыдущего слоя.
        return self.gradInput
    #возвращаем название слоя при его выводе.
    def __repr__(self):
        return "SoftMax"

#блок вычисляет логарифмы вероятностей
#создаём класс LogSoftMax для вычисления логарифмов вероятностей.
class LogSoftMax(Module):
    #создаём слой и подключаем конструктор базового класса.
    def __init__(self):
        super(LogSoftMax, self).__init__()
    #выполняем прямой проход и вычисляем логарифмы вероятностей.
    def updateOutput(self, input):
        #вычитаем максимальное значение в каждой строке для устойчивости вычислений.
        self.output = input - input.max(axis=1, keepdims=True)
        #вычисляем логарифмы вероятностей через экспоненту и сумму значений.
        self.output = self.output - np.log(
            np.exp(self.output).sum(axis=1, keepdims=True)
        )
        #возвращаем полученные значения.
        return self.output
    #выполняем обратный проход и вычисляем градиенты входных данных.
    def updateGradInput(self, input, gradOutput):
        #рассчитываем градиенты с учётом логарифмов вероятностей.
        self.gradInput = gradOutput - np.exp(self.output) * np.sum(
            gradOutput, axis=1, keepdims=True
        )
        #возвращаем градиенты для предыдущего слоя.
        return self.gradInput
    #возвращаем название слоя при его выводе.
    def __repr__(self):
        return "LogSoftMax"

#создаём класс BatchNormalization для нормализации входных данных.
class BatchNormalization(Module):

    #задаём небольшое число, чтобы избежать деления на ноль.
    EPS = 1e-3

    #создаём слой с параметром alpha для обновления средних значений.
    def __init__(self, alpha=0.):
        super(BatchNormalization, self).__init__()
        #сохраняем коэффициент обновления.
        self.alpha = alpha
        #переменные для хранения скользящего среднего и дисперсии.
        self.moving_mean = None
        self.moving_variance = None
        #переменные для хранения среднего и дисперсии текущего набора данных.
        self.batch_mean = None
        self.batch_variance = None
        #переменные для хранения нормализованных данных и обратного стандартного отклонения.
        self.normalized_input = None
        self.inv_std = None

    #выполняем прямой проход и нормализуем входные данные.
    def updateOutput(self, input):
        #если слой находится в режиме обучения:
        if self.training:
            #вычисляем среднее значение каждого признака в текущем наборе данных.
            self.batch_mean = np.mean(input, axis=0)
            #вычисляем дисперсию каждого признака.
            self.batch_variance = np.var(input, axis=0)
            #если скользящие значения ещё не были рассчитаны:
            if self.moving_mean is None:
                #сохраняем текущие средние значения и дисперсии.
                self.moving_mean = self.batch_mean.copy()
                self.moving_variance = self.batch_variance.copy()
            #иначе обновляем скользящие значения с учётом предыдущих результатов.
            else:
                #обновляем скользящее среднее.
                self.moving_mean = (
                    self.alpha * self.moving_mean
                    + (1 - self.alpha) * self.batch_mean
                )
                #обновляем скользящую дисперсию.
                self.moving_variance = (
                    self.alpha * self.moving_variance
                    + (1 - self.alpha) * self.batch_variance
                )
            #используем среднее и дисперсию текущего набора данных.
            mean = self.batch_mean
            variance = self.batch_variance
        #если слой находится в режиме проверки или использования:
        else:
            #проверяем, были ли рассчитаны скользящие значения во время обучения.
            if self.moving_mean is None:
                raise ValueError("Сначала выполните обучение BatchNormalization")
            #используем сохранённые среднее значение и дисперсию.
            mean = self.moving_mean
            variance = self.moving_variance
        #вычисляем обратное стандартное отклонение с учётом EPS.
        self.inv_std = 1.0 / np.sqrt(variance + self.EPS)
        #вычитаем среднее и делим данные на стандартное отклонение.
        self.normalized_input = (input - mean) * self.inv_std
        #сохраняем нормализованные данные как результат работы слоя.
        self.output = self.normalized_input
        return self.output

    #выполняем обратный проход и рассчитываем градиенты.
    def updateGradInput(self, input, gradOutput):
        #если слой находится в режиме обучения:
        if self.training:
            #вычисляем среднее значение градиентов.
            grad_mean = np.mean(gradOutput, axis=0)
            # Вычисляем среднее произведение градиентов на нормализованные данные
            grad_normalized = np.mean(
                gradOutput * self.normalized_input, axis=0
            )
            #рассчитываем градиенты входных данных с учётом нормализации
            self.gradInput = self.inv_std * (
                gradOutput - grad_mean
                - self.normalized_input * grad_normalized
            )
        #если слой не обучается, используем упрощённый расчёт градиентов
        else:
            self.gradInput = gradOutput * self.inv_std
        #возвращаем градиенты для предыдущего слоя
        return self.gradInput

    #возвращаем название слоя при его выводе
    def __repr__(self):
        return "BatchNormalization"

#создаём класс Dropout для отключения части нейронов во время обучения
class Dropout(Module):
    #задаём вероятность отключения нейронов
    def __init__(self, p=0.5):
        super(Dropout, self).__init__()
        #проверяем, что вероятность находится в допустимом диапазоне
        if p < 0 or p >= 1:
            raise ValueError("p должно быть от 0 до 1")
        #сохраняем вероятность отключения нейронов
        self.p = p
        #создаём переменную для хранения маски отключённых нейронов
        self.mask = None

    #выполняем прямой проход
    def updateOutput(self, input):
        #если слой находится в режиме обучения
        if self.training:
            #случайным образом выбираем нейроны, которые останутся активными
            self.mask = (np.random.random(input.shape) > self.p)
            #обнуляем отключённые значения и масштабируем оставшиеся
            self.output = input * self.mask / (1 - self.p)
        #если слой находится в режиме проверки или использования
        else:
            #передаём входные данные без изменений
            self.output = input
            #очищаем маску, так как отключение нейронов не выполняется
            self.mask = None
        #возвращаем результат работы слоя
        return self.output

    #выполняем обратный проход и рассчитываем градиенты
    def updateGradInput(self, input, gradOutput):
        #если слой находится в режиме обучения
        if self.training:
            #передаём градиенты только активным нейронам с учётом масштабирования
            self.gradInput = gradOutput * self.mask / (1 - self.p)
        #если слой не обучается
        else:
            #передаём градиенты без изменений
            self.gradInput = gradOutput
        #возвращаем градиенты для предыдущего слоя
        return self.gradInput

    #возвращаем название слоя при его выводе
    def __repr__(self):
        return "Dropout"

#создаём класс функции активации ReLU
class ReLU(Module):
    #инициализируем базовый класс
    def __init__(self):
        super(ReLU, self).__init__()
    #заменяем отрицательные значения на ноль
    def updateOutput(self, input):
        self.output = np.maximum(input, 0)
        return self.output
    #вычисляем градиент функции активации
    def updateGradInput(self, input, gradOutput):
        self.gradInput = np.multiply(gradOutput, input > 0)
        return self.gradInput
    #возвращаем название слоя
    def __repr__(self):
        return "ReLU"

#создаём класс LeakyReLU для выполнения функции активации
class LeakyReLU(Module):
    #задаём коэффициент наклона для отрицательных значений
    def __init__(self, slope=0.03):
        super(LeakyReLU, self).__init__()
        #сохраняем коэффициент наклона
        self.slope = slope

    #выполняем прямой проход и применяем функцию активации
    def updateOutput(self, input):
        #положительные значения оставляем без изменений, отрицательные умножаем на slope
        self.output = np.where(input > 0, input, self.slope * input)
        return self.output

    #выполняем обратный проход и рассчитываем градиенты
    def updateGradInput(self, input, gradOutput):
        #для положительных значений используем градиент 1, для отрицательных — slope
        self.gradInput = gradOutput * np.where(input > 0, 1, self.slope)
        return self.gradInput

    #возвращаем название слоя при его выводе
    def __repr__(self):
        return "LeakyReLU"

# Создаём обучающие данные
X = np.array([
    [-2, -1, -2],
    [-1, -2, -1],
    [-2, -2, -1],
    [-1, -1, -2],
    [1, 1, 2],
    [2, 1, 1],
    [1, 2, 1],
    [2, 2, 2]
], dtype=float)

# Правильные ответы для каждого примера
y = np.array([0, 0, 0, 0, 1, 1, 1, 1])

#создаём нейросеть
net = Sequential()
#добавляем первый линейный слой с 3 входными и 4 выходными значениями
net.add(Linear(3, 4))
#добавляем функцию активации LeakyReLU
net.add(LeakyReLU())
#добавляем второй линейный слой с 4 входными и 2 выходными значениями
net.add(Linear(4, 2))
#добавляем SoftMax для получения вероятностей двух классов
net.add(SoftMax())

# Скорость обучения
learning_rate = 0.1

# Обучение на 500 эпох
for epoch in range(500):
    #выполняем прямой проход и получаем предсказания нейросети
    output = net.forward(X)
    # Вычисляем среднюю ошибку
    loss = -np.mean(np.log(output[np.arange(len(y)), y] + 1e-12))

    #создаём массив нулевых градиентов размером с выходные данные
    gradOutput = np.zeros_like(output)
    #рассчитываем градиенты ошибки для правильных классов
    gradOutput[np.arange(len(y)), y] = (
        -1 / (len(y) * output[np.arange(len(y)), y])
    )

    # Обратный проход
    net.zeroGradParameters()
    net.backward(X, gradOutput)

    # Обновляем веса и смещения
    for layer in net.modules:
        #проверяем, является ли текущий слой линейным
        if isinstance(layer, Linear):
            #изменяем веса с учётом скорости обучения и градиентов
            layer.W -= learning_rate * layer.gradW
            #изменяем смещения с учётом скорости обучения и градиентов
            layer.b -= learning_rate * layer.gradb
    #каждые 100 эпох выводим номер эпохи и значение ошибки
    if epoch % 100 == 0:
        print("Эпоха:", epoch, "| Ошибка:", loss)

# Проверяем результат обучения
print("\nРезультаты после обучения:")
print(net.forward(X))
print("\nПравильные ответы:")
print(y)


print("Проверка нейросети")
print("Введите три числа для классификации.")
print("Чтобы завершить работу, введите любой символ вместо числа.\n")

while True:
    try:
        a = float(input("Первое число: "))
        b = float(input("Второе число: "))
        c = float(input("Третье число: "))

    except ValueError:
        print("\nРабота нейросети завершена!")
        break

    # Передаём данные нейросети
    user_data = np.array([[a, b, c]])

    # Получаем веротность принадлежности каждому классу
    result = net.forward(user_data)

    # Определяем класс
    predicted_class = np.argmax(result)

    print("\nВероятности:")
    print("Класс 0:", result[0][0])
    print("Класс 1:", result[0][1])

    print("\nНейросеть определила класс:", predicted_class)
    print("-" * 40)