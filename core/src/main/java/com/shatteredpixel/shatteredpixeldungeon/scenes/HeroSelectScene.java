/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.scenes;

import com.shatteredpixel.shatteredpixeldungeon.AnotherMode;
import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Chrome;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.GamesInProgress;
import com.shatteredpixel.shatteredpixeldungeon.Rankings;
import com.shatteredpixel.shatteredpixeldungeon.SPDSettings;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.journal.Journal;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.CheckBox;
import com.shatteredpixel.shatteredpixeldungeon.ui.ExitButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.OptionSlider;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.utils.DungeonSeed;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndChallenges;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndHeroInfo;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndKeyBindings;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndMessage;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndTextInput;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndVictoryCongrats;
import com.watabou.gltextures.TextureCache;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.Camera;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.SkinnedBlock;
import com.watabou.noosa.tweeners.Tweener;
import com.watabou.noosa.ui.Component;
import com.watabou.utils.DeviceCompat;
import com.watabou.utils.GameMath;
import com.watabou.utils.PlatformSupport;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;
import com.watabou.utils.RectF;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.Locale;
import java.util.TimeZone;

public class HeroSelectScene extends PixelScene {

	private Image background;
	private Image fadeLeft, fadeRight;
	private IconButton btnFade; //only on landscape

	//fading UI elements
	private RenderedTextBlock title;
	private ArrayList<StyledButton> heroBtns = new ArrayList<>();
	//모드: 영웅 선택 버튼은 한 줄에 5칸
	//모드: 첫 줄은 원작 영웅 6명(전사~성직자), 둘째 줄부터 모드 영웅(유물수집가~)을 순서대로
	private static final int HERO_COLS = 6;
	private static final int FIRST_ROW = HeroClass.CLERIC.ordinal() + 1;

	private int heroRow( int i ){
		return i < FIRST_ROW ? 0 : 1 + (i - FIRST_ROW) / HERO_COLS;
	}

	private int heroCol( int i ){
		return i < FIRST_ROW ? i : (i - FIRST_ROW) % HERO_COLS;
	}

	private int heroRowSize( int row ){
		int n = heroBtns.size();
		if (row == 0) return Math.min( FIRST_ROW, n );
		return Math.max( 0, Math.min( HERO_COLS, n - FIRST_ROW - (row - 1) * HERO_COLS ) );
	}

	private int heroRows(){
		return heroRow( heroBtns.size() - 1 ) + 1;
	}

	private int heroCols(){
		int c = 0;
		for (int row = 0; row < heroRows(); row++) c = Math.max( c, heroRowSize( row ) );
		return Math.max( 1, c );
	}
	private float heroBarHeight = 24; //세로 화면에서 영웅 버튼 줄들이 차지하는 높이
	private RenderedTextBlock heroName; //only on landscape
	private RenderedTextBlock heroDesc; //only on landscape
	private StyledButton startBtn;
	private IconButton infoButton;
	//모드: 어나더 단추 — 누르면 아래 영웅 버튼이 모두 어나더로 바뀜 (12-26). 어나더가 없는 영웅은 검은 버튼
	private StyledButton anotherBtn;
	//어나더로 바꾸기 전에 고르고 있던 영웅 (그 영웅에게 어나더가 없어 다른 영웅으로 넘어갔을 때, 되돌리면 다시 고름)
	private HeroClass beforeAnother = null;
	private IconButton btnOptions;
	private GameOptions optionsPane;
	private IconButton btnExit;

	private RectF insets;

	private static boolean heroWasRandomized = true;
	private static boolean chalWasRandomized = false;

	@Override
	public void create() {
		super.create();

		Dungeon.hero = null;

		//모드: 영웅을 새로 고르러 왔으면 기본 캐릭터부터
		if (GamesInProgress.selectedClass == null) AnotherMode.selected = false;

		Badges.loadGlobal();
		Journal.loadGlobal();

		insets = Game.platform.getSafeInsets(PlatformSupport.INSET_BLK).scale(1f/defaultZoom);

		float w = (Camera.main.width - insets.left - insets.right);
		float h = (Camera.main.height - insets.top - insets.bottom);

		background = new Image(TextureCache.createSolid(0xFF2d2f31), 0, 0, 800, 450){
			@Override
			public void update() {
				if (GamesInProgress.selectedClass != null) {
					if (rm > 1f) {
						rm -= Game.elapsed;
						gm = bm = rm;
					} else {
						rm = gm = bm = 1;
					}
				}
			}
		};
		background.scale.set(Camera.main.height/background.height);

		background.x = (Camera.main.width - background.width())/2f;
		background.y = (Camera.main.height - background.height())/2f;
		PixelScene.align(background);
		add(background);

		fadeLeft = new Image(TextureCache.createGradient(0xFF000000, 0xFF000000, 0x00000000));
		fadeLeft.x = background.x-2;
		fadeLeft.scale.set(3, background.height());
		add(fadeLeft);

		fadeRight = new Image(fadeLeft);
		fadeRight.x = background.x + background.width() + 2;
		fadeRight.y = background.y + background.height();
		fadeRight.angle = 180;
		add(fadeRight);

		title = PixelScene.renderTextBlock(Messages.get(this, "title"), 12);
		title.hardlight(Window.TITLE_COLOR);
		PixelScene.align(title);
		add(title);

		startBtn = new StyledButton(Chrome.Type.GREY_BUTTON_TR, ""){
			@Override
			protected void onClick() {
				super.onClick();

				if (GamesInProgress.selectedClass == null) return;

				Dungeon.hero = null;
				Dungeon.daily = Dungeon.dailyReplay = false;
				Dungeon.initSeed();
				ActionIndicator.clearAction();
				InterlevelScene.mode = InterlevelScene.Mode.DESCEND;

				Game.switchScene( InterlevelScene.class );
			}
		};
		startBtn.icon(Icons.get(Icons.ENTER));
		startBtn.setSize(80, 21);
		startBtn.textColor(Window.TITLE_COLOR);
		add(startBtn);
		startBtn.visible = startBtn.active = false;

		infoButton = new IconButton(Icons.get(Icons.INFO)){
			@Override
			protected void onClick() {
				super.onClick();
				HeroClass cls = GamesInProgress.selectedClass;
				if (cls != null) {
					Window info = new WndHeroInfo(GamesInProgress.selectedClass);
					if (landscape()) {
						info.offset((int)(w / 6), 0);
					}
					ShatteredPixelDungeon.scene().addToFront(info);
				}
			}

			@Override
			protected String hoverText() {
				return Messages.titleCase(Messages.get(WndKeyBindings.class, "hero_info"));
			}
		};
		infoButton.visible = infoButton.active = false;
		infoButton.setSize(20, 21);
		add(infoButton);

		anotherBtn = new StyledButton(Chrome.Type.GREY_BUTTON_TR, Messages.get(AnotherMode.class, "button"), 7){
			@Override
			protected void onClick() {
				super.onClick();
				toggleAnother();
			}
		};
		anotherBtn.setSize(anotherBtn.reqWidth() + 6, 21);
		anotherBtn.visible = anotherBtn.active = false;
		add(anotherBtn);

		for (HeroClass cl : HeroClass.values()){
			//모드: 유물수집가·정령사·마법 기사·뱀파이어는 도적·사냥꾼·결투자·성직자 칸의 어나더로만 나옴
			if (AnotherMode.isGuest(cl)) continue;
			HeroBtn button = new HeroBtn(cl);
			add(button);
			heroBtns.add(button);
		}

		optionsPane = new GameOptions();
		optionsPane.visible = optionsPane.active = false;
		optionsPane.layout();
		add(optionsPane);

		btnOptions = new IconButton(Icons.get(Icons.PREFS)){
			@Override
			protected void onClick() {
				super.onClick();
				optionsPane.visible = !optionsPane.visible;
				optionsPane.active = !optionsPane.active;
			}

			@Override
			protected void onPointerDown() {
				super.onPointerDown();
			}

			@Override
			protected void onPointerUp() {
				updateOptionsColor();
			}

			@Override
			protected String hoverText() {
				return Messages.get(HeroSelectScene.class, "options");
			}
		};
		updateOptionsColor();
		btnOptions.visible = false;

		if(!SPDSettings.intro()){
			add(btnOptions);
		}

		if (!Badges.isUnlocked(Badges.Badge.VICTORY) && !DeviceCompat.isDebug()){
			Dungeon.challenges = 0;
			SPDSettings.challenges(0);
			SPDSettings.customSeed("");
		}

		if (landscape()){
			float leftArea = Math.max(100, w/3f);
			float uiHeight = Math.min(h-20, 300);
			float uiSpacing = (uiHeight-120)/2f;

			if (uiHeight >= 160) uiSpacing -= 5;
			if (uiHeight >= 180) uiSpacing -= 6;

			background.x += insets.left + leftArea/6f;

			float fadeLeftScale = 47 * (leftArea - background.x)/leftArea;
			fadeLeft.scale = new PointF(3 + Math.max(0, fadeLeftScale), background.height());

			title.setPos(insets.left + (leftArea - title.width())/2f, (h-uiHeight)/2f);
			align(title);

			//모드: 첫 줄 원작 영웅 6명, 둘째 줄 모드 영웅 (줄마다 가운데 정렬)
			int cols = heroCols();
			int btnWidth = (int)Math.max(HeroBtn.MIN_WIDTH, Math.min(HeroBtn.MIN_WIDTH + 15, (leftArea - (cols-1)) / cols));
			int btnHeight = HeroBtn.HEIGHT;
			if (uiHeight >= 180){
				btnHeight += 6;
			}

			float curY = title.bottom() + uiSpacing;
			for (int i = 0; i < heroBtns.size(); i++){
				int row = heroRow(i);
				int inRow = heroRowSize(row);
				float rowX = insets.left + (leftArea - btnWidth * inRow - (inRow-1))/2f;
				StyledButton button = heroBtns.get(i);
				button.setRect(rowX + heroCol(i)*(btnWidth+1), curY + row*(btnHeight+1), btnWidth, btnHeight);
				align(button);
			}

			heroName = renderTextBlock(9);
			heroName.setPos(insets.left, heroBtns.get(heroBtns.size()-1).bottom()+5);
			add(heroName);

			if (uiHeight >= 160){
				heroDesc = renderTextBlock(6);
			} else {
				heroDesc = renderTextBlock(5);
			}
			heroDesc.align(RenderedTextBlock.CENTER_ALIGN);
			heroDesc.setPos(insets.left, heroName.bottom()+5);
			add(heroDesc);

			startBtn.text(Messages.titleCase(Messages.get(this, "start")));
			startBtn.setSize(startBtn.reqWidth()+8, 21);
			startBtn.setPos(insets.left + (leftArea - startBtn.width())/2f, title.top() + uiHeight - startBtn.height());
			align(startBtn);

			btnFade = new IconButton(Icons.CHEVRON.get()){
				@Override
				protected void onClick() {
					enable(false);
					parent.add(new Tweener(parent, 0.5f) {
						@Override
						protected void updateValues(float progress) {
							uiAlpha = 1 - progress;
							updateFade();
						}
					});
				}
			};
			btnFade.icon().originToCenter();
			btnFade.icon().angle = 270f;
			btnFade.visible = btnFade.active = false;
			btnFade.setRect(startBtn.left()-20, startBtn.top(), 20, 21);
			align(btnFade);
			add(btnFade);

			btnOptions.setRect(startBtn.right(), startBtn.top(), 20, 21);
			optionsPane.setPos(btnOptions.right(), btnOptions.top() - optionsPane.height() - 2);
			align(optionsPane);
		} else {
			background.visible = false;

			//모드: 화면 아래 첫 줄에 원작 영웅 6명, 둘째 줄에 모드 영웅 (줄마다 가운데 정렬)
			int cols = heroCols();
			int rows = heroRows();
			int btnWidth = (int)Math.max(HeroBtn.MIN_WIDTH, Math.min(HeroBtn.MIN_WIDTH + 15, w / cols));
			heroBarHeight = rows * HeroBtn.HEIGHT;

			float topY = insets.top + h - heroBarHeight + 3;
			for (int i = 0; i < heroBtns.size(); i++){
				int row = heroRow(i);
				int inRow = heroRowSize(row);
				float rowX = insets.left + (w - btnWidth * inRow) / 2f;
				boolean last = row == rows - 1;
				heroBtns.get(i).setRect(rowX + heroCol(i)*btnWidth, topY + row*HeroBtn.HEIGHT, btnWidth, HeroBtn.HEIGHT + (last ? insets.bottom : 0));
			}

			//add a darkening bar along bottom
			if (insets.bottom > 0){
				SkinnedBlock bar = new SkinnedBlock(Camera.main.width, insets.bottom, TextureCache.createSolid(0xAA000000));
				bar.y = h + insets.top;
				add(bar);

				PointerArea blocker = new PointerArea(0, Camera.main.width - insets.bottom, Camera.main.width, insets.bottom);
				add(blocker);
			}

			title.setPos(insets.left + (w - title.width()) / 2f, insets.top + (h - heroBarHeight - title.height() - 4));

			btnOptions.setRect(heroBtns.get(0).left() + 16, Camera.main.height-heroBarHeight-16, 20, 21);
			optionsPane.setPos(heroBtns.get(0).left(), 0);
		}

		btnExit = new ExitButton();
		int ofs = PixelScene.landscape() ? 0 : 4;
		btnExit.setPos( Camera.main.width - btnExit.width() - ofs, ofs );
		add( btnExit );
		btnExit.visible = btnExit.active = !SPDSettings.intro();

		PointerArea fadeResetter = new PointerArea(0, 0, Camera.main.width, Camera.main.height){
			@Override
			public boolean onSignal(PointerEvent event) {
				if (event != null && event.type == PointerEvent.Type.UP){
					if (uiAlpha == 0 && landscape()){
						parent.add(new Tweener(parent, 0.5f) {
							@Override
							protected void updateValues(float progress) {
								uiAlpha = progress;
								updateFade();
							}

							@Override
							protected void onComplete() {
								resetFade();
							}
						});
					} else {
						resetFade();
					}
				}
				return false;
			}
		};
		add(fadeResetter);
		resetFade();

		if (GamesInProgress.selectedClass != null){
			setSelectedHero(GamesInProgress.selectedClass);
		} else {
			placeAnotherBtn();
		}

		if (Badges.isUnlocked(Badges.Badge.VICTORY) && !SPDSettings.victoryNagged()) {
			SPDSettings.victoryNagged(true);
			add(new WndVictoryCongrats());
		}

		fadeIn();

	}

	private static String experimentLabel(){
		return Messages.get(HeroSelectScene.class, "experiment") + " : "
				+ Messages.get(HeroSelectScene.class, SPDSettings.experiment() ? "experiment_on" : "experiment_off");
	}

	private void updateOptionsColor(){
		if (SPDSettings.experiment()){
			btnOptions.icon().hardlight(1.6f, 0.7f, 1.6f);
		} else if (!SPDSettings.customSeed().isEmpty()){
			btnOptions.icon().hardlight(1f, 1.5f, 0.67f);
		} else if (SPDSettings.challenges() != 0){
			btnOptions.icon().hardlight(2f, 1.33f, 0.5f);
		} else {
			btnOptions.icon().resetColor();
		}
	}

	private void setSelectedHero(HeroClass cl){
		GamesInProgress.selectedClass = cl;
		GamesInProgress.randomizedClass = false;
		//모드: 어나더 자리의 영웅이면 어나더 쪽, 어나더가 없거나 잠겨 있으면 기본 쪽
		if (AnotherMode.isGuest(cl)) AnotherMode.selected = true;
		else if (!AnotherMode.supported(cl) || !AnotherMode.available(cl)) AnotherMode.selected = false;
		boolean another = AnotherMode.selected;
		refreshHeroBtns();
		String clTitle = another ? AnotherMode.title(cl) : cl.title();
		String clShort = another ? AnotherMode.shortDesc(cl) : cl.shortDesc();

		//어나더 캐릭터는 어나더 그림으로 (이 화면에서는 고른 것을 따름)
		AnotherMode.lookOverride = another;
		try {
			//loading these big jpgs fails sometimes, so we have a catch for it
			background.texture(cl.splashArt());
		} catch (Exception e){
			Game.reportException(e);
			background.texture(TextureCache.createSolid(0xFF2d2f31));
			background.frame(0, 0, 800, 450);
		}
		//모드: 도트판 그림은 800x450보다 크게 저장돼 있어 그림마다 화면 높이에 맞춤
		background.scale.set(Camera.main.height/background.height);
		background.visible = true;
		background.hardlight(1.5f,1.5f,1.5f);
		//전용 그림이 없는 어나더는 보랏빛으로
		if (another && !AnotherMode.isGuest(cl) && cl.splashArt().equals(AnotherMode.baseSplash(cl))) background.hardlight(1.6f,1.25f,1.75f);

		float leftPortion = Math.max(100, (Camera.main.width - insets.left - insets.right)/3f);

		if (landscape()) {

			heroName.visible = heroDesc.visible = true;
			heroName.text(Messages.titleCase(clTitle));
			heroName.hardlight(Window.TITLE_COLOR);
			heroName.setPos(insets.left + (leftPortion - heroName.width() - 20)/2f, heroName.top());
			align(heroName);

			heroDesc.text(clShort);
			heroDesc.maxWidth(80);
			heroDesc.setPos(insets.left +(leftPortion - heroDesc.width())/2f, heroName.bottom() + 5);
			align(heroDesc);

			while(startBtn.top() < heroDesc.bottom()){
				heroDesc.maxWidth(heroDesc.maxWidth()+10);
				heroDesc.setPos(Math.max(insets.left, (leftPortion - heroDesc.width())/2f), heroName.bottom() + 5);
				align(heroDesc);
			}

			//모드: '어나더' 단추가 시작 단추를 덮지 않게, 자리가 모자라면 설명을 넓게 펴서 줄 수를 줄임
			while (startBtn.top() < heroDesc.bottom() + anotherBtn.height() + 4 && heroDesc.maxWidth() + 10 <= leftPortion){
				heroDesc.maxWidth(heroDesc.maxWidth()+10);
				heroDesc.setPos(insets.left + (leftPortion - heroDesc.width())/2f, heroName.bottom() + 5);
				align(heroDesc);
			}

			btnFade.visible = btnFade.active = true;

			startBtn.visible = startBtn.active = true;

			infoButton.visible = infoButton.active = true;
			infoButton.setPos(heroName.right(), heroName.top() + (heroName.height() - infoButton.height())/2f);
			align(infoButton);

			btnOptions.visible = btnOptions.active = !SPDSettings.intro();

		} else {
			title.visible = false;

			startBtn.visible = startBtn.active = true;
			startBtn.text(Messages.titleCase(clTitle));
			startBtn.setSize(startBtn.reqWidth() + 8, 21);

			startBtn.setPos((Camera.main.width - startBtn.width())/2f, (Camera.main.height - insets.bottom - heroBarHeight + 2 - startBtn.height()));
			PixelScene.align(startBtn);

			infoButton.visible = infoButton.active = true;
			infoButton.setPos(startBtn.right(), startBtn.top());

			btnOptions.visible = btnOptions.active = !SPDSettings.intro();
			btnOptions.setPos(startBtn.left()-btnOptions.width(), startBtn.top());

			optionsPane.setPos(heroBtns.get(0).left(), startBtn.top() - optionsPane.height() - 2);
			align(optionsPane);
		}

		placeAnotherBtn();

		updateOptionsColor();
	}

	//모드: 어나더 단추의 자리와 빛깔 (어나더를 보는 중이면 금빛)
	private void placeAnotherBtn(){
		if (landscape()){
			float leftPortion = Math.max(100, (Camera.main.width - insets.left - insets.right)/3f);
			float top = GamesInProgress.selectedClass != null ? heroDesc.bottom() + 3 : heroBtns.get(heroBtns.size()-1).bottom() + 5;
			anotherBtn.setPos(insets.left + (leftPortion - anotherBtn.width())/2f, top);
			//그래도 모자라면 시작 단추 줄 오른쪽 끝에
			if (anotherBtn.bottom() > startBtn.top()) anotherBtn.setPos(startBtn.right() + 21, startBtn.top());
		} else {
			//시작 단추 줄 위 오른쪽 (화면 밖으로 잘리지 않게)
			float startTop = Camera.main.height - insets.bottom - heroBarHeight + 2 - 21;
			anotherBtn.setPos(Camera.main.width - insets.right - anotherBtn.width() - 2, startTop - anotherBtn.height() - 3);
		}
		align(anotherBtn);
		anotherBtn.visible = anotherBtn.active = true;
		anotherBtn.textColor(AnotherMode.selected ? 0xFFD45A : 0xCCCCCC);
	}

	//모드: 기본 ↔ 어나더. 영웅 버튼이 모두 함께 바뀜
	private void toggleAnother(){
		AnotherMode.selected = !AnotherMode.selected;
		HeroClass cl = GamesInProgress.selectedClass;
		if (AnotherMode.selected){
			beforeAnother = null;
			if (cl != null && AnotherMode.available(cl)){
				cl = AnotherMode.pick(cl, true);
			} else if (cl != null){
				//고르고 있던 영웅에게 (열린) 어나더가 없으면 열려 있는 첫 어나더로
				beforeAnother = cl;
				cl = null;
				for (HeroClass c : HeroClass.values()){
					if (AnotherMode.available(c)){
						cl = AnotherMode.pick(c, true);
						break;
					}
				}
			}
		} else {
			if (beforeAnother != null) cl = beforeAnother;
			else if (cl != null) cl = AnotherMode.base(cl);
			beforeAnother = null;
			if (cl != null && !cl.isUnlocked()) cl = null;
		}
		if (cl != null) setSelectedHero(cl);
		else            clearSelectedHero();
		resetFade();
	}

	//모드: 아무 영웅도 고르지 않은 처음 모습으로 (열린 어나더가 하나도 없을 때)
	private void clearSelectedHero(){
		GamesInProgress.selectedClass = null;
		GamesInProgress.randomizedClass = false;
		AnotherMode.lookOverride = AnotherMode.selected;
		refreshHeroBtns();

		background.texture(TextureCache.createSolid(0xFF2d2f31));
		background.frame(0, 0, 800, 450);
		background.scale.set(Camera.main.height/background.height);
		background.resetColor();
		background.visible = landscape();

		title.visible = true;
		startBtn.visible = startBtn.active = false;
		infoButton.visible = infoButton.active = false;
		btnOptions.visible = btnOptions.active = false;
		optionsPane.visible = optionsPane.active = false;
		if (landscape()){
			heroName.visible = heroDesc.visible = false;
			btnFade.visible = btnFade.active = false;
		}
		placeAnotherBtn();
	}

	private void refreshHeroBtns(){
		for (StyledButton b : heroBtns){
			((HeroBtn) b).refresh();
		}
	}

	//모드: 지금 보는 쪽(기본/어나더)에서 고를 수 있는 영웅인지
	private static boolean pickable(HeroClass cl){
		return AnotherMode.selected ? AnotherMode.available(cl) : cl.isUnlocked();
	}

	private static HeroClass randomHero(){
		ArrayList<HeroClass> list = new ArrayList<>();
		for (HeroClass cl : HeroClass.values()){
			if (!AnotherMode.isGuest(cl) && pickable(cl)) list.add(AnotherMode.pick(cl, AnotherMode.selected));
		}
		return list.isEmpty() ? HeroClass.WARRIOR : Random.element(list);
	}

	private float uiAlpha;

	@Override
	public void update() {
		super.update();
		if (SPDSettings.intro() && Rankings.INSTANCE.totalNumber > 0){
			SPDSettings.intro(false);
		}
		btnExit.visible = btnExit.active = !SPDSettings.intro();
		//do not fade when a window is open
		for (Object v : members){
			if (v instanceof Window) resetFade();
		}
		if (!PixelScene.landscape() && GamesInProgress.selectedClass != null) {
			if (uiAlpha > 0f){
				uiAlpha -= Game.elapsed/4f;
			}
			updateFade();
		}
	}

	private void updateFade(){
		float alpha = GameMath.gate(0f, uiAlpha, 1f);
		title.alpha(alpha);
		for (StyledButton b : heroBtns){
			b.enable(alpha != 0);
			b.alpha(alpha);
		}
		if (heroName != null){
			heroName.alpha(alpha);
			heroDesc.alpha(alpha);
			btnFade.enable(alpha != 0);
			btnFade.icon().alpha(alpha);
		}
		startBtn.enable(alpha != 0);
		startBtn.alpha(alpha);
		btnExit.enable(btnExit.visible && alpha != 0);
		btnExit.icon().alpha(alpha);
		optionsPane.active = optionsPane.visible && alpha != 0;
		optionsPane.alpha(alpha);
		btnOptions.enable(alpha != 0);
		btnOptions.icon().alpha(alpha);
		infoButton.enable(alpha != 0);
		infoButton.icon().alpha(alpha);
		anotherBtn.enable(anotherBtn.visible && alpha != 0);
		anotherBtn.alpha(alpha);

		if (landscape()){

			int w = (int)(Camera.main.width - insets.left - insets.right);

			background.x = insets.left + (w - background.width())/2f;

			float leftPortion = Math.max(100, w/3f);

			background.x += (leftPortion/2f)*alpha;

			float fadeLeftScale = 47 * (leftPortion - (background.x - insets.left))/leftPortion;
			fadeLeft.scale.x = 3 + Math.max(fadeLeftScale, 0)*alpha;
			fadeLeft.x = background.x-4;
			fadeRight.x = background.x + background.width() + 4;
		}

		fadeLeft.x = background.x-5;
		fadeRight.x = background.x + background.width() + 5;

		fadeLeft.visible = background.x > 0 || (alpha > 0 && landscape());
		fadeRight.visible = background.x + background.width() < Camera.main.width;
	}

	private void resetFade(){
		//starts fading after 4 seconds, fades over 4 seconds.
		uiAlpha = 2f;
		updateFade();
	}

	@Override
	public void destroy() {
		//다른 화면에서는 지금 판(또는 그 화면이 정한 것)을 따름
		AnotherMode.lookOverride = null;
		super.destroy();
	}

	@Override
	protected void onBackPressed() {
		if (btnExit.active){
			ShatteredPixelDungeon.switchScene(TitleScene.class);
		} else {
			super.onBackPressed();
		}
	}

	private class HeroBtn extends StyledButton {

		private HeroClass cl;

		private static final int MIN_WIDTH = 20;
		private static final int HEIGHT = 24;

		HeroBtn ( HeroClass cl ){
			super(Chrome.Type.GREY_BUTTON_TR, "");

			this.cl = cl;

			refresh();

		}

		//모드: [0] 기본 그림, [1] 어나더 그림 (한 번 만든 것을 다시 씀)
		private final Image[] looks = new Image[2];
		private int shown = -1;
		//어나더를 보는데 이 영웅에게는 어나더가 없음 → 검은 버튼
		private boolean empty = false;

		//지금 이 칸이 보여 주는 영웅 (어나더 쪽이면 성직자 칸은 뱀파이어처럼 짝지은 영웅)
		private HeroClass shownClass(){
			return AnotherMode.pick(cl, AnotherMode.selected);
		}

		private void refresh(){
			int look = AnotherMode.selected ? 1 : 0;
			if (shown == look) return;
			shown = look;
			empty = look == 1 && !AnotherMode.exists(cl);
			if (empty){
				icon(null);
			} else {
				if (looks[look] == null){
					Boolean was = AnotherMode.lookOverride;
					AnotherMode.lookOverride = look == 1;
					HeroClass c = shownClass();
					looks[look] = c.hdSheet() != null ? HeroSprite.hdPortrait(c, 18f) : new Image(c.spritesheet(), 0, 90, 12, 15);
					AnotherMode.lookOverride = was;
				}
				icon(looks[look]);
			}
			bg.resetColor();
		}

		@Override
		public void alpha(float value) {
			super.alpha(value);
			//검은 버튼은 뒤가 거의 비치지 않게
			if (empty) bg.am = value * 1.8f;
		}

		@Override
		public void update() {
			super.update();
			if (empty){
				bg.hardlight(0.08f, 0.08f, 0.08f);
				bg.am = GameMath.gate(0f, uiAlpha, 1f) * 1.8f;
				return;
			}
			if (shownClass() != GamesInProgress.selectedClass){
				if (!pickable(cl)){
					icon.brightness(0.1f);
				} else {
					icon.brightness(0.6f);
				}
			} else {
				icon.brightness(1f);
			}
		}

		@Override
		protected void onClick() {
			super.onClick();

			if (empty){
				ShatteredPixelDungeon.scene().addToFront( new WndMessage(Messages.get(AnotherMode.class, "none", cl.title())));
			} else if (AnotherMode.selected && !AnotherMode.available(cl)){
				//아직 열리지 않은 어나더: 기본 캐릭터를 여는 방법을 알려 줌
				ShatteredPixelDungeon.scene().addToFront( new WndMessage(Messages.get(AnotherMode.class, "locked", cl.title(), AnotherMode.title(cl))
						+ "\n\n" + Messages.get(HeroClass.class, cl.name()+"_unlock")));
			} else if( !AnotherMode.selected && !cl.isUnlocked() ){
				ShatteredPixelDungeon.scene().addToFront( new WndMessage(cl.unlockMsg()));
			} else if (GamesInProgress.selectedClass == shownClass()) {
				Window w = new WndHeroInfo(shownClass());
				if (landscape()){
					w.offset(Camera.main.width/6, 0);
				}
				ShatteredPixelDungeon.scene().addToFront(w);
			} else {
				beforeAnother = null;
				setSelectedHero(shownClass());
			}
		}

		@Override
		protected void layout() {
			super.layout();
			//if we're super tall (i.e. rendering into display inset) then put hero at the top
			if (height > 30 && icon != null) {
				icon.y = y + (HEIGHT - icon.height()) / 2f;
			}
		}
	}

	private class GameOptions extends Component {

		private NinePatch bg;

		private ArrayList<StyledButton> buttons;
		private ArrayList<ColorBlock> spacers;

		protected StyledButton challengeButton;

		@Override
		protected void createChildren() {

			bg = Chrome.get(Chrome.Type.GREY_BUTTON_TR);
			add(bg);

			buttons = new ArrayList<>();
			spacers = new ArrayList<>();
			StyledButton seedButton = new StyledButton(Chrome.Type.BLANK, Messages.get(HeroSelectScene.class, "custom_seed"), 6){
				@Override
				protected void onClick() {
					if (!Badges.isUnlocked(Badges.Badge.VICTORY) && !DeviceCompat.isDebug()){
						ShatteredPixelDungeon.scene().addToFront( new WndTitledMessage(
								Icons.get(Icons.SEED),
								Messages.get(HeroSelectScene.class, "custom_seed"),
								Messages.get(HeroSelectScene.class, "custom_seed_nowin"))
						);
						return;
					}

					String existingSeedtext = SPDSettings.customSeed();
					ShatteredPixelDungeon.scene().addToFront( new WndTextInput(Messages.get(HeroSelectScene.class, "custom_seed_title"),
							Messages.get(HeroSelectScene.class, "custom_seed_desc"),
							existingSeedtext,
							20,
							false,
							Messages.get(HeroSelectScene.class, "custom_seed_set"),
							Messages.get(HeroSelectScene.class, "custom_seed_clear")){
						@Override
						public void onSelect(boolean positive, String text) {
							text = DungeonSeed.formatText(text);
							long seed = DungeonSeed.convertFromText(text);

							if (positive && seed != -1){

								for (GamesInProgress.Info info : GamesInProgress.checkAll()){
									if (info.customSeed.isEmpty() && info.seed == seed){
										SPDSettings.customSeed("");
										icon.resetColor();
										ShatteredPixelDungeon.scene().addToFront(new WndMessage(Messages.get(HeroSelectScene.class, "custom_seed_duplicate")));
										return;
									}
								}

								SPDSettings.customSeed(text);
								icon.hardlight(1f, 1.5f, 0.67f);
							} else {
								SPDSettings.customSeed("");
								icon.resetColor();
							}
							updateOptionsColor();
						}
					});
				}
			};
			seedButton.leftJustify = true;
			seedButton.icon(Icons.get(Icons.SEED));
			if (!SPDSettings.customSeed().isEmpty()) seedButton.icon().hardlight(1f, 1.5f, 0.67f);;
			buttons.add(seedButton);
			add(seedButton);

			//모드: 실험 모드 - 테스터가 쓰던 아이템을 들고 시작. 도감·배지·점수에 영향 없음 (설정 → 연결 설정에서 켰을 때만 버튼이 나옴)
			if (SPDSettings.devTools()) {
				StyledButton experimentButton = new StyledButton(Chrome.Type.BLANK, experimentLabel(), 6){
					@Override
					protected void onClick() {
						final StyledButton self = this;
						ShatteredPixelDungeon.scene().addToFront(new WndOptions(
								new com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite(com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet.CRYSTAL_CHEST),
								Messages.get(HeroSelectScene.class, "experiment"),
								Messages.get(HeroSelectScene.class, "experiment_desc"),
								Messages.get(HeroSelectScene.class, "experiment_turn_on"),
								Messages.get(HeroSelectScene.class, "experiment_turn_off")){
							@Override
							protected void onSelect(int index) {
								SPDSettings.experiment(index == 0);
								self.text(experimentLabel());
								self.icon().alpha(SPDSettings.experiment() ? 1f : 0.4f);
								updateOptionsColor();
							}
						});
					}
				};
				experimentButton.leftJustify = true;
				experimentButton.icon(new com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite(com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet.CRYSTAL_CHEST));
				experimentButton.icon().alpha(SPDSettings.experiment() ? 1f : 0.4f);
				buttons.add(experimentButton);
				add(experimentButton);
			}

			StyledButton dailyButton = new StyledButton(Chrome.Type.BLANK, Messages.get(HeroSelectScene.class, "daily"), 6){

				private static final long SECOND = 1000;
				private static final long MINUTE = 60 * SECOND;
				private static final long HOUR = 60 * MINUTE;
				private static final long DAY = 24 * HOUR;

				@Override
				protected void onClick() {
					super.onClick();

					if (!Badges.isUnlocked(Badges.Badge.VICTORY) && !DeviceCompat.isDebug()){
						ShatteredPixelDungeon.scene().addToFront( new WndTitledMessage(
								Icons.get(Icons.CALENDAR),
								Messages.get(HeroSelectScene.class, "daily"),
								Messages.get(HeroSelectScene.class, "daily_nowin"))
						);
						return;
					}

					long diff = (SPDSettings.lastDaily() + DAY) - Game.realTime;
					if (diff > 24*HOUR){
						ShatteredPixelDungeon.scene().addToFront(new WndMessage(Messages.get(HeroSelectScene.class, "daily_unavailable_long", (diff / DAY)+1)));
						return;
					}

					for (GamesInProgress.Info game : GamesInProgress.checkAll()){
						if (game.daily){
							ShatteredPixelDungeon.scene().addToFront(new WndMessage(Messages.get(HeroSelectScene.class, "daily_existing")));
							return;
						}
					}

					Image icon = Icons.get(Icons.CALENDAR);
					if (diff <= 0)  icon.hardlight(0.5f, 1f, 2f);
					else            icon.hardlight(1f, 0.5f, 2f);
					ShatteredPixelDungeon.scene().addToFront(new WndOptions(
							icon,
							Messages.get(HeroSelectScene.class, "daily"),
							diff > 0 ?
								Messages.get(HeroSelectScene.class, "daily_repeat") :
								Messages.get(HeroSelectScene.class, "daily_desc"),
							Messages.get(HeroSelectScene.class, "daily_yes"),
							Messages.get(HeroSelectScene.class, "daily_no")){
						@Override
						protected void onSelect(int index) {
							if (index == 0){
								if (diff <= 0) {
									long time = Game.realTime - (Game.realTime % DAY);

									//earliest possible daily for v4.0 is Apr 01 2026
									//which is 20,544 days after Jan 1 1970
									time = Math.max(time, 20_544 * DAY);

									SPDSettings.lastDaily(time);
									Dungeon.dailyReplay = false;
								} else {
									Dungeon.dailyReplay = true;
								}

								Dungeon.hero = null;
								Dungeon.daily = true;
								Dungeon.initSeed();
								ActionIndicator.clearAction();
								InterlevelScene.mode = InterlevelScene.Mode.DESCEND;

								Game.switchScene( InterlevelScene.class );
							}
						}
					});
				}

				private long timeToUpdate = 0;

				private final SimpleDateFormat dateFormat = new SimpleDateFormat("HH:mm:ss", Locale.ROOT);
				{
					dateFormat.setTimeZone(TimeZone.getTimeZone("UTC"));
				}

				@Override
				public void update() {
					super.update();

					if (Game.realTime > timeToUpdate && visible){
						long diff = (SPDSettings.lastDaily() + DAY) - Game.realTime;

						if (diff > 0){
							if (diff > 30*HOUR){
								text("30:00:00+");
							} else {
								text(dateFormat.format(new Date(diff)));
							}
							timeToUpdate = Game.realTime + SECOND;
						} else {
							text(Messages.get(HeroSelectScene.class, "daily"));
							timeToUpdate = Long.MAX_VALUE;
						}
					}

				}
			};
			dailyButton.leftJustify = true;
			dailyButton.icon(Icons.get(Icons.CALENDAR));
			add(dailyButton);
			buttons.add(dailyButton);

			challengeButton = new StyledButton(Chrome.Type.BLANK, Messages.get(WndChallenges.class, "title"), 6){
				@Override
				protected void onClick() {
					if (!Badges.isUnlocked(Badges.Badge.VICTORY) && !DeviceCompat.isDebug()){
						ShatteredPixelDungeon.scene().addToFront( new WndTitledMessage(
								Icons.get(Icons.CHALLENGE_GREY),
								Messages.get(WndChallenges.class, "title"),
								Messages.get(HeroSelectScene.class, "challenges_nowin")
						));
						return;
					}

					ShatteredPixelDungeon.scene().addToFront(new WndChallenges(SPDSettings.challenges(), true) {
						public void onBackPressed() {
							super.onBackPressed();
							icon(Icons.get(SPDSettings.challenges() > 0 ? Icons.CHALLENGE_COLOR : Icons.CHALLENGE_GREY));
							updateOptionsColor();
						}
					} );
				}
			};
			challengeButton.leftJustify = true;
			challengeButton.icon(Icons.get(SPDSettings.challenges() > 0 ? Icons.CHALLENGE_COLOR : Icons.CHALLENGE_GREY));
			add(challengeButton);
			buttons.add(challengeButton);

			int unlockedCount = 0;
			for (HeroClass cls : HeroClass.values()){
				if (!AnotherMode.isGuest(cls) && cls.isUnlocked()) unlockedCount++;
			}

			if (unlockedCount >= 2) {
				StyledButton randomButton = new StyledButton(Chrome.Type.BLANK, Messages.get(HeroSelectScene.class, "randomize"), 6) {
					@Override
					protected void onClick() {

						if (Badges.isUnlocked(Badges.Badge.VICTORY) || DeviceCompat.isDebug()){
							ShatteredPixelDungeon.scene().addToFront(new WndRandomize());
						} else {

							beforeAnother = null;
							setSelectedHero(randomHero());
							GamesInProgress.randomizedClass = true;
						}
					}
				};
				randomButton.leftJustify = true;
				randomButton.icon(Icons.SHUFFLE.get());
				buttons.add(randomButton);
				add(randomButton);
			}

			for (int i = 1; i < buttons.size(); i++){
				ColorBlock spc = new ColorBlock(1, 1, 0xFF000000);
				add(spc);
				spacers.add(spc);
			}
		}

		private class WndRandomize extends Window {

			CheckBox chkHero;
			CheckBox chkChals;
			OptionSlider optChals;

			public WndRandomize(){
				super();

				chkHero = new CheckBox(Messages.get(HeroSelectScene.class, "randomize_hero")){
					@Override
					public void checked(boolean value) {
						super.checked(value);
						heroWasRandomized = value;
					}
				};
				chkHero.setRect(0, 0, 120, 16);
				chkHero.checked(heroWasRandomized);
				add(chkHero);

				chkChals = new CheckBox(Messages.get(HeroSelectScene.class, "randomize_chals")){
					@Override
					public void checked(boolean value) {
						super.checked(value);
						optChals.enable(value);
						chalWasRandomized = value;
					}
				};
				chkChals.setRect(0, 20, 120, 16);
				add(chkChals);

				int max = Challenges.MAX_CHALS;
				optChals = new OptionSlider(Messages.get(HeroSelectScene.class, "randomize_chals_title"), "0", Integer.toString(max), 0, max) {
					@Override
					protected void onChange() {
						//do nothing immediately
					}
				};
				optChals.enable(false);
				optChals.setSelectedValue(Challenges.activeChallenges(SPDSettings.challenges()));
				optChals.setRect(0, 38, 120, 22);
				add(optChals);

				chkChals.checked(chalWasRandomized);

				RedButton btnCancel = new RedButton(Messages.get(HeroSelectScene.class, "randomize_cancel")){
					@Override
					protected void onClick() {
						super.onClick();
						hide();
					}
				};
				btnCancel.setRect(61, 64, 60, 16);
				add(btnCancel);

				RedButton btnConfirm = new RedButton(Messages.get(HeroSelectScene.class, "randomize_confirm")){
					@Override
					protected void onClick() {
						super.onClick();
						hide();

						if (chkChals.checked()){
							int chals = optChals.getSelectedValue();
							ArrayList<Integer> chalMasks = new ArrayList<>();
							for (int i = 0; i < Challenges.MAX_CHALS; i++){
								chalMasks.add((int)Math.pow(2, i));
							}
							Random.shuffle(chalMasks);
							int mask = 0;
							for (int i = 0; i < chals; i++){
								mask += chalMasks.remove(0);
							}
							SPDSettings.challenges(mask);
							challengeButton.icon(Icons.get(SPDSettings.challenges() > 0 ? Icons.CHALLENGE_COLOR : Icons.CHALLENGE_GREY));
							ShatteredPixelDungeon.scene().addToFront(new WndChallenges(mask, false));
						}

						if (chkHero.checked()){
							beforeAnother = null;
							setSelectedHero(randomHero());
							GamesInProgress.randomizedClass = true;
						} else {
							setSelectedHero(GamesInProgress.selectedClass);
						}
					}
				};
				btnConfirm.setRect(0, 64, 60, 16);
				add(btnConfirm);

				resize(120, (int)btnConfirm.bottom());

			}

		}

		@Override
		protected void layout() {
			super.layout();

			bg.x = x;
			bg.y = y;

			int width = 0;
			for (StyledButton btn : buttons){
				if (width < btn.reqWidth()) width = (int)btn.reqWidth();
			}
			width += bg.marginHor();

			int top = (int)y + bg.marginTop() - 1;
			int i = 0;
			for (StyledButton btn : buttons){
				btn.setRect(x+bg.marginLeft(), top, width - bg.marginHor(), 16);
				top = (int)btn.bottom();
				if (i < spacers.size()) {
					spacers.get(i).size(btn.width(), 1);
					spacers.get(i).x = btn.left();
					spacers.get(i).y = PixelScene.align(btn.bottom()-0.5f);
					i++;
				}
			}

			this.width = width;
			this.height = top+bg.marginBottom()-y-1;
			bg.size(this.width, this.height);

		}

		private void alpha( float value ){
			bg.alpha(value);

			for (StyledButton btn : buttons){
				btn.alpha(value);
			}

			for (ColorBlock spc : spacers){
				spc.alpha(value);
			}
		}
	}

}
