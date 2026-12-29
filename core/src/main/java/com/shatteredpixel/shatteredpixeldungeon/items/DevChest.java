/*
 * Shattered Pixel Dungeon 모드: 테스터 직업용 개발자 상자
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.Image;
import com.watabou.utils.Reflection;

import java.lang.reflect.Modifier;
import java.util.ArrayList;

//원하는 아이템을 골라 즉시 얻을 수 있는 개발자용 아이템
public class DevChest extends Item {

	public static final String AC_OPEN = "OPEN";

	{
		image = ItemSpriteSheet.CRYSTAL_CHEST;
		defaultAction = AC_OPEN;
		unique = true;
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_OPEN );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_OPEN )) {
			showCategories( 0 );
		}
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public boolean isIdentified() {
		return true;
	}

	@Override
	public int value() {
		return 0;
	}

	//분류 안에서 실제로 만들 수 있는 아이템 클래스만 골라냄
	private static ArrayList<Class<?>> itemClasses( Catalog cat ){
		ArrayList<Class<?>> result = new ArrayList<>();
		for (Class<?> cls : cat.items()){
			if (Item.class.isAssignableFrom(cls) && !Modifier.isAbstract(cls.getModifiers())){
				result.add(cls);
			}
		}
		return result;
	}

	//단추 하나로 꺼내는 것: 아이템 클래스, 영혼의 활은 어떤 모습인지까지, 시공의 결정은 몇 성인지까지
	private static class Pick {
		final Class<?> cls;
		final SpiritBow.Form form;
		int stars = 0;

		Pick( Class<?> cls, SpiritBow.Form form ){
			this.cls = cls;
			this.form = form;
		}

		Item make(){
			if (stars > 0) return new com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal( stars );
			return form != null ? SpiritBow.of( form ) : (Item) Reflection.newInstance( cls );
		}

		String label( Item sample ){
			if (sample == null) return cls.getSimpleName();
			if (stars > 0) return Messages.titleCase( sample.name() );
			return Messages.titleCase( form != null ? SpiritBow.formName( form ) : sample.trueName() );
		}
	}

	//영혼의 활은 원래 활·전직별 변형·마법궁이 저마다 단추 하나 ('기타 장비' 분류)
	private static ArrayList<Pick> picks( Catalog cat ){
		ArrayList<Pick> result = new ArrayList<>();
		if (cat == Catalog.SCROLLS) result.add( new Pick( DevEnchanter.class, null ) );   //원하는 마법을 골라 부여하는 테스터용 주문서
		for (Class<?> cls : itemClasses( cat )){
			if (cls == SpiritBow.class){
				for (SpiritBow.Form f : SpiritBow.Form.values()) result.add( new Pick( cls, f ) );
			} else {
				result.add( new Pick( cls, null ) );
			}
		}
		return result;
	}

	//분류 하나: 도감의 분류, 또는 맨 뒤에 붙는 '직업 전용 장비'
	private static class Section {
		final Catalog cat;
		Section( Catalog cat ){ this.cat = cat; }
		String title(){ return cat != null ? cat.title() : txt( "exclusive" ); }
		ArrayList<Pick> picks(){ return cat != null ? DevChest.picks( cat ) : exclusives(); }
	}

	//직업·전직이 처음부터 지니거나 그 직업의 가게에서만 사는 것들. 도감에 없어 앞 분류에서는 꺼낼 수 없음 (12-29, 사용자 요청)
	//새 직업 전용 아이템을 만들고 도감에 넣지 않으면 여기에 더할 것
	private static final Class<?>[] EXCLUSIVE = {
			//도박사 · 마스터
			com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck.class,
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.TrumpDeck.class,
			BrokenDeck.class, ChipCase.class,
			//테이머 · 소환사
			TamingCapsule.class, ExplorerToolbag.class,
			com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome.class,
			com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractSeal.class,
			com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonScroll.class,
			com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal.class,
			//뱀파이어 · 정령사 · 마법 기사
			com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.class,
			com.shatteredpixel.shatteredpixeldungeon.items.artifacts.LiquidGold.class,
			com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand.class,
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay.class,
			//막대 장인 · 자객
			com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.class,
			OilKit.class, OilFlask.Animal.class, OilFlask.Plant.class,
			//하이 롤러: 플래티넘 라운지의 물건
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.ArcanaCard.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.MiniAnkh.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.ReversalTonic.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.FortuneTonic.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.LastStandTonic.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.FocusTonic.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.WhetstoneCharm.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.FeatherCharm.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.RibbonCharm.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.ChipCharm.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.BellCharm.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.KnotCharm.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.FangCharm.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.FireTalisman.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.PoisonTalisman.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.ParalysisTalisman.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.FrostTalisman.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.ShockTalisman.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.LuckyDie.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.EscapeChip.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.SmokeCard.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.FirstAidBandage.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.GoldenCenser.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.GildedSeal.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.GoldenHourglass.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.GoldenScales.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.PlatinumSteak.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.GildedMacaron.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.CarrotCake.class,
			com.shatteredpixel.shatteredpixeldungeon.items.platinum.JackpotCocktail.class
	};

	private static ArrayList<Pick> exclusives(){
		ArrayList<Pick> result = new ArrayList<>();
		for (Class<?> cls : EXCLUSIVE){
			if (cls == com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal.class){
				for (int s = 1; s <= 4; s++){
					Pick p = new Pick( cls, null );
					p.stars = s;
					result.add( p );
				}
			} else {
				result.add( new Pick( cls, null ) );
			}
		}
		return result;
	}

	private static String txt( String key, Object... args ){
		return Messages.get(DevChest.class, key, args);
	}

	//개발자 상자 창: 모든 아이템을 분류별 제목 아래 아이콘 격자로 한 화면에 늘어놓고 위아래로 넘겨 봄.
	// 아이콘을 누르면 바로 받고, 창은 열린 채로 남아 여러 개를 연달아 고를 수 있음.
	// 아래 막대로 받을 개수(쌓이는 아이템)와 강화 수치(강화할 수 있는 아이템·유물·장신구)를 정함. 마지막 위치와 설정은 기억함
	private static void showCategories( final int page ){
		GameScene.show( new WndDevChest() );
	}

	//개발자 상자 창 (쪽 넘김 방식): 위에서 분류를 고르고, 가운데에 아이콘과 이름이 함께 적힌 단추가 쪽마다 늘어섬.
	// 아이템 단추를 누르면 바로 받고 창은 그대로. 아래에서 쪽을 넘기고, 막대를 끌어 받을 개수와 강화 수치를 정함.
	// 마지막으로 보던 분류·쪽과 설정은 기억함
	public static class WndDevChest extends com.shatteredpixel.shatteredpixeldungeon.ui.Window {

		private static final int MAX_QTY = 100, MAX_LVL = 20;
		//골라 둔 값 (분류를 옮겨도 남음. 유물처럼 끝값이 낮은 분류에서는 그 끝값까지만 씀)
		private static int qty = 1, lvl = 0;
		private static int catIdx = 0, page = 0;
		private static boolean pickingCategory = false;

		private static final int BTN_H = 18;

		private final ArrayList<Section> cats = new ArrayList<>();
		private final ArrayList<com.watabou.noosa.ui.Component> cells = new ArrayList<>();

		private final int cols;
		private final int rows;
		private final float gridTop;

		private final com.shatteredpixel.shatteredpixeldungeon.ui.RedButton catBtn;
		private final com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock pageTxt;
		private final com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock got;
		private final float gotY;
		private final float pageTop;
		private final com.shatteredpixel.shatteredpixeldungeon.ui.SliderBar qtyBar, lvlBar;
		//지금 분류에서 개수를 쓰는지, 강화 수치의 끝값 (0이면 강화가 없는 분류)
		private boolean qtyUsed = true;
		private int maxLvl = MAX_LVL;

		public WndDevChest(){
			super();
			for (Catalog cat : Catalog.values()){
				if (!itemClasses( cat ).isEmpty()) cats.add( new Section( cat ) );
			}
			cats.add( new Section( null ) );
			if (catIdx >= cats.size()) catIdx = 0;

			boolean wide = com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.landscape();
			//창 틀까지 화면 안에 들어오게 (예전엔 양옆이 잘렸음)
			int w = Math.min( wide ? 240 : 140, (int) com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.uiCamera.width - chrome.marginHor() );
			int h = Math.min( (int) com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.uiCamera.height - 20, wide ? 210 : 260 );
			resize( w, h );
			cols = wide ? 3 : 2;

			com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock title =
					com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.renderTextBlock( Messages.titleCase( txt( "name" ) ), 9 );
			title.hardlight( TITLE_COLOR );
			title.setPos( (w - title.width()) / 2f, 1 );
			add( title );

			//분류: ◀ [이름 - 누르면 분류 목록] ▶
			float cy = title.bottom() + 3;
			com.shatteredpixel.shatteredpixeldungeon.ui.RedButton prevCat = new com.shatteredpixel.shatteredpixeldungeon.ui.RedButton( "<", 8 ){
				@Override
				protected void onClick() {
					catIdx = (catIdx + cats.size() - 1) % cats.size(); page = 0; pickingCategory = false; refresh();
				}
			};
			com.shatteredpixel.shatteredpixeldungeon.ui.RedButton nextCat = new com.shatteredpixel.shatteredpixeldungeon.ui.RedButton( ">", 8 ){
				@Override
				protected void onClick() {
					catIdx = (catIdx + 1) % cats.size(); page = 0; pickingCategory = false; refresh();
				}
			};
			catBtn = new com.shatteredpixel.shatteredpixeldungeon.ui.RedButton( "", 7 ){
				@Override
				protected void onClick() {
					pickingCategory = !pickingCategory; page = 0; refresh();
				}
			};
			prevCat.setRect( 0, cy, 18, 16 );
			nextCat.setRect( w - 18, cy, 18, 16 );
			catBtn.setRect( 20, cy, w - 40, 16 );
			add( prevCat ); add( nextCat ); add( catBtn );
			gridTop = cy + 18;

			//아래: 개수·강화 막대, 그 위에 쪽 넘김, 그 위에 받은 아이템 표시
			qtyBar = new com.shatteredpixel.shatteredpixeldungeon.ui.SliderBar( 1, MAX_QTY, qty ){
				@Override
				protected String label( int v ){ return qtyUsed ? txt( "qty", v ) : txt( "qty_none" ); }
				@Override
				protected void onChange( int v ){ qty = v; }
			};
			lvlBar = new com.shatteredpixel.shatteredpixeldungeon.ui.SliderBar( 0, MAX_LVL, lvl ){
				@Override
				protected String label( int v ){ return maxLvl > 0 ? txt( "lvl", v ) : txt( "lvl_none" ); }
				@Override
				protected void onChange( int v ){ lvl = v; }
			};
			int barH = com.shatteredpixel.shatteredpixeldungeon.ui.SliderBar.HEIGHT;
			float barTop = h - (wide ? barH : 2 * barH + 3);
			qtyBar.setRect( 0, barTop, wide ? w / 2f - 3 : w, barH );
			lvlBar.setRect( wide ? w / 2f + 3 : 0, h - barH, wide ? w / 2f - 3 : w, barH );
			add( qtyBar ); add( lvlBar );

			pageTop = barTop - 20;
			float py = pageTop;
			com.shatteredpixel.shatteredpixeldungeon.ui.RedButton prevPage = new com.shatteredpixel.shatteredpixeldungeon.ui.RedButton( txt( "prev" ), 7 ){
				@Override
				protected void onClick() {
					if (page > 0){ page--; refresh(); }
				}
			};
			com.shatteredpixel.shatteredpixeldungeon.ui.RedButton nextPage = new com.shatteredpixel.shatteredpixeldungeon.ui.RedButton( txt( "next" ), 7 ){
				@Override
				protected void onClick() {
					if (page < pageCount() - 1){ page++; refresh(); }
				}
			};
			prevPage.setRect( 0, py, 44, 16 );
			nextPage.setRect( w - 44, py, 44, 16 );
			add( prevPage ); add( nextPage );
			pageTxt = com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.renderTextBlock( "", 7 );
			add( pageTxt );

			got = com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.renderTextBlock( "", 6 );
			got.hardlight( 0x88FF88 );
			add( got );
			gotY = py - 9;

			rows = Math.max( 1, (int) ((gotY - 1 - gridTop) / (BTN_H + 1)) );
			refresh();
		}

		private int perPage(){ return cols * rows; }

		private int count(){
			return pickingCategory ? cats.size() : cats.get( catIdx ).picks().size();
		}

		private int pageCount(){ return Math.max( 1, (count() + perPage() - 1) / perPage() ); }

		private void refresh(){
			for (com.watabou.noosa.ui.Component c : cells){
				c.killAndErase();
				c.destroy();
			}
			cells.clear();
			if (page >= pageCount()) page = pageCount() - 1;

			setBars();
			catBtn.text( pickingCategory ? txt( "pick_category" ) : Messages.titleCase( cats.get( catIdx ).title() ) );

			float cw = (width - (cols - 1)) / (float) cols;
			int start = page * perPage();
			int end = Math.min( start + perPage(), count() );
			ArrayList<Pick> picks = pickingCategory ? null : cats.get( catIdx ).picks();
			for (int i = start; i < end; i++){
				final int idx = i;
				com.shatteredpixel.shatteredpixeldungeon.ui.RedButton b;
				if (pickingCategory){
					b = new com.shatteredpixel.shatteredpixeldungeon.ui.RedButton( Messages.titleCase( cats.get( i ).title() ), 6 ){
						@Override
						protected void onClick() {
							catIdx = idx; page = 0; pickingCategory = false; refresh();
						}
					};
				} else {
					final Pick pick = picks.get( i );
					Item sample = pick.make();
					b = new com.shatteredpixel.shatteredpixeldungeon.ui.RedButton( pick.label( sample ), 6 ){
						@Override
						protected void onClick() {
							String name = give( pick, qtyUsed ? qty : 1, Math.min( lvl, maxLvl ) );
							if (name != null) showGot( name );
						}
					};
					if (sample != null){
						ItemSprite icon = new ItemSprite( sample );
						//단추보다 큰 그림(마법궁)은 단추 안에 들어오게
						if (icon.height() > 16) icon.scale.set( 16f / icon.height() );
						b.icon( icon );
					}
					b.leftJustify = true;
				}
				b.multiline = true;
				int k = i - start;
				b.setRect( (k % cols) * (cw + 1), gridTop + (k / cols) * (BTN_H + 1), cw, BTN_H );
				add( b );
				cells.add( b );
			}

			pageTxt.text( (page + 1) + "/" + pageCount() );
			pageTxt.setPos( (width - pageTxt.width()) / 2f, pageTop + (16 - pageTxt.height()) / 2f );
		}

		private void showGot( String name ){
			got.text( txt( "got", name ) );
			got.setPos( (width - got.width()) / 2f, gotY );
		}

		//분류에 맞춰 막대의 끝값을 바꾸고, 쓸 데 없는 막대는 흐리게
		private int barsFor = -1;
		private void setBars(){
			if (barsFor == catIdx) return;
			barsFor = catIdx;
			qtyUsed = false;
			maxLvl = 0;
			for (Pick p : cats.get( catIdx ).picks()){
				Item it = p.make();
				if (it == null) continue;
				if (it.stackable) qtyUsed = true;
				maxLvl = Math.max( maxLvl, maxLevel( it ) );
			}
			qtyBar.set( 1, MAX_QTY, qtyUsed ? qty : 1, qtyUsed );
			lvlBar.set( 0, Math.max( 1, maxLvl ), maxLvl > 0 ? lvl : 0, maxLvl > 0 );
		}

		//꺼낼 때 붙일 수 있는 가장 높은 강화 수치
		private static int maxLevel( Item it ){
			if (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact) return 10;
			if (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.trinkets.Trinket) return 3;
			return it.isUpgradable() ? MAX_LVL : 0;
		}
	}

	//선택한 아이템을 감정된 상태로 가방에 넣음 (가방이 가득 차면 발밑에 떨어뜨림)
	private static String give( Pick pick, int qty, int lvl ){
		Item item = pick.make();
		if (item == null) return null;

		item.identify();
		//쌓이는 아이템은 고른 개수만큼, 강화할 수 있는 아이템은 고른 수치까지 강화
		if (item.stackable && qty > 1) item.quantity( qty );
		lvl = Math.min( lvl, WndDevChest.maxLevel( item ) );
		if (lvl > 0){
			//유물은 화면에 보이는 수치(0~10)로 맞춤. 단계가 적은 유물(샌들 3·사슬과 모래시계 5)은 가장 가까운 단계
			if (item instanceof com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact){
				((com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact) item).transferUpgrade( lvl );
				if (item.level() == 0) item.upgrade();   //+1을 골랐는데 단계가 적어 0으로 반올림되면 첫 단계로
			} else {
				for (int i = 0; i < lvl; i++) item.upgrade();
			}
		}
		//현대 세계 코인은 넉넉하게 1000개
		if (item instanceof com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin) item.quantity(1000);
		String name = Messages.titleCase(item.title());
		if (item.collect()){
			GLog.p(txt("got", name));
		} else {
			Dungeon.level.drop(item, Dungeon.hero.pos).sprite.drop();
			GLog.i(txt("dropped", name));
		}
		return name;
	}
}
