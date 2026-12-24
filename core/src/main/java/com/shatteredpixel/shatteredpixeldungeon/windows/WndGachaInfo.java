/*
 * Shattered Pixel Dungeon 모드: 뽑기 확률·보상 정보
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.GachaArt;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Image;
import com.watabou.noosa.ui.Component;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

//배너의 확률·천장·나오는 보상 목록. 아이템 줄을 누르면 그 아이템의 정보
public class WndGachaInfo extends Window {

	private static final int WIDTH_P = 150;
	private static final int WIDTH_L = 190;
	private static final int ICON = 16;

	private int width;

	//누를 수 있는 줄
	private static class Row {
		float top, bottom;
		Item item;
	}
	private final ArrayList<Row> rows = new ArrayList<>();

	public WndGachaInfo( Gacha.Banner banner ){
		super();
		useMasterSilk();

		width = Math.min( PixelScene.landscape() ? WIDTH_L : WIDTH_P, (int) PixelScene.uiCamera.width - 10 );
		int height = Math.min( PixelScene.landscape() ? 170 : 230, (int) PixelScene.uiCamera.height - 30 );
		resize( width, height );

		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title", banner.title() ) ), 8 );
		title.hardlight( TITLE_COLOR );
		title.maxWidth( width );
		title.setPos( (width - title.width()) / 2f, 1 );
		add( title );
		float top = title.bottom() + 3;
		ColorBlock line = new ColorBlock( width, 1, 0xFF222222 );
		line.y = top - 2;
		add( line );

		ScrollPane pane = new ScrollPane( new Component() ){
			@Override
			public void onClick( float x, float y ) {
				for (Row r : rows){
					if (y >= r.top && y < r.bottom){
						GameScene.show( new WndInfoItem( r.item ) );
						return;
					}
				}
			}
		};
		add( pane );
		pane.setRect( 0, top, width, height - top );
		Component c = pane.content();

		float y = 1;

		//확률과 천장
		y = header( c, Messages.get( this, "h_rates" ), 0xFFFFFF, y );
		//마스터의 전직 '극한의 승부사': 4성 칸이 통째로 없음
		boolean edge = Gacha.edge();
		LuckyChips lc = Dungeon.hero.buff( LuckyChips.class );
		String p6 = Gacha.pct( Gacha.rate6() ), p5 = Gacha.pct( Gacha.rate5( lc ) ), p3 = Gacha.pct( Gacha.rate3( lc ) );
		if (edge) y = text( c, Messages.get( this, "rates_edge", p6, p5, p3, LuckyChips.pity5Cap( Dungeon.hero ) ), y );
		else y = text( c, Messages.get( this, Gacha.master() ? "rates_master" : "rates", LuckyChips.pity5Cap( Dungeon.hero ) ), y );

		//배너 규칙
		y = header( c, Messages.get( this, "h_banner" ), 0xFFFFFF, y );
		switch (banner){
			case CASINO: case STORM: case STEAM: case LIBRARY: case ALIEN: {
				Item feat = preview( Gacha.featuredGear( banner ), 1 );
				y = text( c, Messages.get( this, edge ? "rule_theme_edge" : "rule_theme", banner.theme.title(), feat.name() ), y );
				break;
			}
			case AUCTION: {
				Class<? extends Artifact> a = Gacha.featuredArtifact();
				if (a == null){
					y = text( c, Messages.get( this, "rule_auction_empty" ), y );
				} else {
					y = text( c, Messages.get( this, "rule_auction", Reflection.newInstance( a ).name() ), y );
				}
				break;
			}
			case TABLE: default:
				y = text( c, Messages.get( this, edge ? "rule_table_edge" : "rule_table" ), y );
				break;
		}

		boolean m = Gacha.master();
		//어나더 캐릭터 마스터: 6성 전설 장비
		if (m){
			y = header( c, Messages.get( this, "h_six" ), Gacha.starColor( 6 ), y, 6 );
			Class<?> legend = Gacha.legendOf( banner );
			y = text( c, Messages.get( this, legend != null ? "six_one" : "six_any", Gacha.LEGEND_LVL ), y );
			for (Class<?> g : (legend != null ? new Class<?>[]{ legend } : Gacha.LEGENDS)){
				Item it = Gacha.legend( g );
				y = itemRow( c, it, Messages.get( this, "row_six", it.name() ), y );
			}
		}

		//5성
		y = header( c, edge ? Messages.get( this, "h_five_e", p5 ) : Messages.get( this, m ? "h_five_m" : "h_five" ), Gacha.starColor( 5 ), y, 5 );
		//유물 배너는 유물이 남아 있는 동안 5성이 모두 유물 (유물은 이 배너에서만 나옴)
		boolean relicOnly = banner == Gacha.Banner.AUCTION && Gacha.featuredArtifact() != null;
		if (m) y = text( c, Messages.get( this, relicOnly ? "five_master_relic" : edge ? "five_master_edge" : "five_master" ), y );
		if (!relicOnly){
			Class<?>[] five = banner.theme != null ? banner.theme.five : Gacha.FIVE_GEAR;
			for (Class<?> g : five){
				Item it = preview( g, 1 );
				it.masterForged = m;
				boolean feat = banner.gearPickup() && g == Gacha.featuredGear( banner );
				y = itemRow( c, it, Messages.get( this, feat ? "row_five_pickup" : "row_five", it.name() ), y );
			}
		} else {
			Artifact a = Reflection.newInstance( Gacha.featuredArtifact() );
			a.identify();
			y = itemRow( c, a, Messages.get( this, m ? "row_artifact_pickup_m" : "row_artifact_pickup", a.name() ), y );
			y = iconRow( c, ItemSpriteSheet.ARTIFACT_HOLDER, Messages.get( this, m ? "row_artifact_m" : "row_artifact", Gacha.artifactsLeft().size() ), y );
		}

		//4성
		if (!edge) y = fourRows( c, banner, m, y );

		//3성
		y = header( c, edge ? Messages.get( this, "h_three_e", p3 ) : Messages.get( this, m ? "h_three_m" : "h_three" ), Gacha.starColor( 3 ), y, 3 );
		if (m){
			y = iconRow( c, ItemSpriteSheet.SEED_HOLDER, Messages.get( this, edge ? "row_seed_edge" : "row_seed" ), y );
			y = iconRow( c, ItemSpriteSheet.STONE_HOLDER, Messages.get( this, edge ? "row_stone_edge" : "row_stone" ), y );
		} else {
			y = iconRow( c, ItemSpriteSheet.POTION_HOLDER, Messages.get( this, "row_potion" ), y );
			y = iconRow( c, ItemSpriteSheet.SCROLL_HOLDER, Messages.get( this, "row_scroll" ), y );
			y = iconRow( c, ItemSpriteSheet.FOOD_HOLDER, Messages.get( this, "row_food" ), y );
			if (banner == Gacha.Banner.CASINO){
				//로열 카지노 고유 음식: 음식 칸의 60%
				for (Class<?> f : Gacha.CASINO_FOODS){
					Item it = preview( f, 0 );
					y = itemRow( c, it, Messages.get( this, "row_casino_food", it.name() ), y );
				}
			}
			y = iconRow( c, ItemSpriteSheet.STRAWBERRY_MILK, Messages.get( this, "row_buff" ), y );
		}

		//칩 얻는 법
		y = header( c, Messages.get( this, "h_chips" ), LuckyChips.CHIP_COLOR, y );
		y = text( c, Messages.get( this, "chips", LuckyChips.killsPerChip( Dungeon.hero ),
				LuckyChips.CHAMPS_PER_CHIP, LuckyChips.BOSS_CHIPS ), y );

		c.setSize( width, y + 2 );
		pane.scrollTo( 0, 0 );
	}

	private float fourRows( Component c, Gacha.Banner banner, boolean m, float y ){
		y = header( c, Messages.get( this, m ? "h_four_m" : "h_four" ), Gacha.starColor( 4 ), y, 4 );
		for (Class<?> g : (banner.theme != null ? banner.theme.four : Gacha.FOUR_GEAR)){
			Item it = preview( g, 0 );
			it.masterForged = m;
			y = itemRow( c, it, Messages.get( this, "row_four", it.name() ), y );
		}
		if (m){
			//마스터 전용 4성: 투척 무기·마법 막대
			for (Class<?> g : Gacha.MASTER_FOUR){
				Item it = preview( g, 0 );
				y = itemRow( c, it, Messages.get( this, "row_four_master", it.name() ), y );
			}
		}
		y = iconRow( c, ItemSpriteSheet.WEAPON_HOLDER, Messages.get( this, "row_regular" ), y );
		if (m){
			y = iconRow( c, ItemSpriteSheet.POTION_HOLDER, Messages.get( this, "row_exotic" ), y );
			//12-20 밤: 3성에서 올라온 귀한 씨앗·룬석
			for (Class<?> g : new Class<?>[]{ com.shatteredpixel.shatteredpixeldungeon.plants.Sungrass.Seed.class,
					com.shatteredpixel.shatteredpixeldungeon.plants.Starflower.Seed.class,
					com.shatteredpixel.shatteredpixeldungeon.items.stones.StoneOfEnchantment.class,
					com.shatteredpixel.shatteredpixeldungeon.items.stones.StoneOfClairvoyance.class }){
				Item it = preview( g, 0 );
				y = itemRow( c, it, Messages.get( this, "row_rare_supply", it.name() ), y );
			}
		}
		return y;
	}

	private Item preview( Class<?> cls, int lvl ){
		//마스터라면 마스터판(전용 그림·이름)으로
		Item it = Gacha.showGear( cls );
		it.level( lvl );
		it.identify( false );
		return it;
	}

	private float header( Component c, String text, int color, float y ){
		return header( c, text, color, y, 0 );
	}

	//머리글 (별 그림이 있으면 앞에 별)
	private float header( Component c, String text, int color, float y, int stars ){
		y += 2;
		float x = 0;
		for (int i = 0; i < stars; i++){
			Image s = GachaArt.star( stars, false );
			s.x = x;
			s.y = y + 1;
			c.add( s );
			x += 5;
		}
		if (stars > 0) x += 2;
		RenderedTextBlock t = PixelScene.renderTextBlock( text, 7 );
		t.hardlight( color );
		t.setPos( x, y );
		c.add( t );
		return t.bottom() + 2;
	}

	private float text( Component c, String text, float y ){
		RenderedTextBlock t = PixelScene.renderTextBlock( 6 );
		t.text( text, width - 4 );
		t.setPos( 2, y );
		c.add( t );
		return t.bottom() + 2;
	}

	private float itemRow( Component c, Item it, String text, float y ){
		float bottom = iconRow( c, new ItemSprite( it ), text, y );
		Row r = new Row();
		r.top = y;
		r.bottom = bottom;
		r.item = it;
		rows.add( r );
		return bottom;
	}

	private float iconRow( Component c, int image, String text, float y ){
		return iconRow( c, new ItemSprite( image ), text, y );
	}

	private float iconRow( Component c, ItemSprite icon, String text, float y ){
		RenderedTextBlock t = PixelScene.renderTextBlock( 6 );
		t.text( text, width - ICON - 6 );
		float h = Math.max( ICON, t.height() );
		icon.x = 2 + (ICON - icon.width()) / 2f;
		icon.y = y + (h - icon.height()) / 2f;
		PixelScene.align( icon );
		c.add( icon );
		t.setPos( ICON + 5, y + (h - t.height()) / 2f );
		PixelScene.align( t );
		c.add( t );
		return y + h + 1;
	}
}
